; =====================================================================
;  Those who lie in the Catacombs, and do not: bones that walk, a skull, a spider, the sexton, a hand under the floor.  (What a cast is: cast_dead.asm.  Their drawings: tools/bonefolk.py.)
;  Kinds, as in the other casts: 1 on a floor, 2 in the air, 3 under a ceiling, 7 and 8 on a floor
; =====================================================================
            include "../build/main.inc"
            org CASTCODE
            jp think
            jp drawn
            db 6,5,4, 5,5,3, 6,5,4, 0,0,0, 0,0,0, 0,0,0, 8,6,6, 4,6,4
RATTLES     equ 70                  ; the bones: a heap so long; then it stirs,
STANDS      equ 92                  ; and then it walks again, as good as new
ASNEW       equ 10
AIMS        equ 14                  ; the skull: until then it looks at her
SPENT       equ 40
DAZED       equ 60                  ; it has hit a wall
SOBER       equ 100
DEEP        equ 40                  ; the spider's thread: two rows each
THROWS      equ 14                  ; the sexton: until then he digs
LANDS       equ THROWS+24
AGAIN       equ 62
SINKS       equ 64                  ; struck: down he goes,
UPHERE      equ 74                  ; and comes up somewhere else
UPAGAIN     equ 84
PINCH       equ 22                  ; the hand: held so long, it hurts
LETGO       equ 80
OPENS       equ 116
; (IX) thinks.  (bx), (by) = its middle
think:      ld a,(ix+0)
            cp 8
            jp z,.hand
            cp 7
            jp z,.sexton
            cp 2
            jp z,.skull
            jp nc,.spider
; ---------------------------------------------------------------- bones: struck down they are only a heap.  Strike the heap, or they stand again
            ld a,(ix+9)
            or a
            jr nz,.heap
            ld a,(ix+5)
            and 31
            jr nz,.walk
            ld bc,60*256+20
            call hnear
            call c,facing
.walk:      ld a,(warm)
            or a
            jr nz,.go
            bit 0,(ix+5)
            jr nz,.bones
.go:        call ahead
            jr nc,.bones
            ld a,(ix+7)
            xor 1
            ld (ix+7),a
.bones:     ld bc,10*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            call strength
            cp (ix+6)
            jp c,th_cuts            ; not enough yet
            ld c,a
            call pop_num
            ld (ix+8),8
            ld (ix+9),1
            ld (ix+6),1
            ld a,F_GONE
            jp sfx
.heap:      inc (ix+9)
            cp RATTLES
            jr nz,.h1
            ld a,F_CRACKLE
            call sfx
.h1:        ld a,(ix+9)
            cp STANDS
            jp c,th_shots
            ld (ix+9),0
            ld (ix+6),ASNEW
            ret
; ---------------------------------------------------------------- a skull: goes to her height, looks at her, and comes straight on.  Against a wall it is dazed
.skull:     ld a,(ix+9)
            or a
            jr nz,.aims
            ld bc,72*256+34
            call hnear
            jr nc,.bob
            ld (ix+9),1
            call facing
.bob:       ld a,(ix+5)
            and 7
            jp nz,.teeth
            bit 3,(ix+5)
            ld de,1
            jr z,.by
            ld de,-1
.by:        call try_y
            jp .teeth
.aims:      inc (ix+9)
            cp AIMS
            jr nc,.flies
            ld hl,(hy)              ; as high as her head
            ld de,-14
            add hl,de
            ld de,(by)
            call apart
            cp 2
            jr c,.teeth
            ld a,(sidebit)
            or a
            ld de,2
            jr z,.ay
            ld de,-2
.ay:        call try_y
            jr .teeth
.flies:     jr nz,.f1
            ld a,F_SHOT
            call sfx
            ld a,AIMS
.f1:        cp SPENT
            jr nc,.after
            ld de,4
            bit 0,(ix+7)
            jr z,.fx
            ld de,-4
.fx:        call try_x
            jr nc,.teeth
            ld (ix+9),DAZED
            ld a,F_LAND
            jp sfx
.after:     cp DAZED
            jr nc,.dazed
            cp DAZED-1
            jr c,.teeth
            ld (ix+9),0
            jr .teeth
.dazed:     cp SOBER
            jr c,.falls
            ld (ix+9),0
.falls:     ld de,2
            cp DAZED+9
            call c,try_y
            jp th_shots
.teeth:     ld bc,9*256+9
            call hnear
            call c,hurt
            jp th_shots
; ---------------------------------------------------------------- the spider: comes down on whoever is under it, hangs there, goes up.  (ix+9) its thread, (ix+7) 0 up there, 1 down, 2 hangs, 3 up again
.spider:    ld l,(ix+9)
            ld h,0
            add hl,hl
            ld de,(by)
            add hl,de
            ld de,1
            add hl,de
            ld (by),hl
            ld a,(ix+7)
            or a
            jr nz,.busy
            ld bc,18*256+100
            call hnear
            jp nc,.bites
            ld hl,(hy)
            ld de,(by)
            or a
            sbc hl,de
            jr c,.bites
            ld (ix+7),1
            ld (ix+5),0
            ld a,F_CRACKLE
            call sfx
            jr .bites
.busy:      dec a
            jr nz,.hangs
            ld a,(ix+5)
            cp 7
            jr c,.bites
            ld a,(ix+9)
            cp DEEP
            jr nc,.stay
            ld hl,(hy)
            ld de,-10
            add hl,de
            ld de,(by)
            or a
            sbc hl,de
            jr c,.stay
            ld hl,(by)
            ld de,10
            add hl,de
            ex de,hl
            ld hl,(bx)
            call cellat
            call stops
            jr c,.stay
            inc (ix+9)
            inc (ix+9)
            inc (ix+9)
            jr .bites
.stay:      ld (ix+7),2
            ld (ix+5),0
            jr .bites
.hangs:     dec a
            jr nz,.climbs
            ld a,(ix+5)
            cp 26
            jr c,.bites
.climb:     ld (ix+7),3
            jr .bites
.climbs:    ld a,(ix+9)
            or a
            jr z,.home
            dec (ix+9)
            jr .bites
.home:      ld a,(ix+5)
            cp 60
            jr c,.bites
            ld (ix+7),0
.bites:     ld bc,12*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+7),3
            jp th_cuts
; ---------------------------------------------------------------- the sexton: what he throws goes over whoever stands close to him.  Struck, he goes down, and comes up behind her
.sexton:    ld a,(ix+9)
            or a
            jr nz,.digs
            ld bc,90*256+30
            call hnear
            jr nc,.sword
            call facing
            ld (ix+9),1
            jr .sword
.digs:      inc (ix+9)
            cp SINKS
            jr nc,.under
            cp THROWS
            jr c,.sword
            jr nz,.d1
            ld a,F_SHOT
            call sfx
.d1:        ld a,(ix+9)
            cp AGAIN
            jr c,.d2
            ld (ix+9),0
.d2:        cp LANDS
            jr nc,.sword
            ld hl,(bx)
            push hl
            ld hl,(by)
            push hl
            call clod
            ld hl,(bx)
            add hl,bc
            ld (bx),hl
            ex de,hl
            ld de,(by)
            add hl,de
            ld de,5
            add hl,de
            ld (by),hl
            ld bc,9*256+9
            call hnear
            call c,hurt
            pop hl
            ld (by),hl
            pop hl
            ld (bx),hl
.sword:     ld bc,8*256+9
            call hnear
            call c,hurt
            ld a,(ix+8)
            or a
            ret nz
            call cut
            ret nc
            ld (ix+9),SINKS
            jp th_cuts
.under:     cp UPHERE
            jr z,.moves
            cp UPAGAIN
            ret c
            ld (ix+9),0
            ret
.moves:     ld a,F_LAND
            call sfx
            ld hl,(hx)              ; the other side of her
            ld de,(bx)
            call apart
            ld a,(sidebit)
            or a
            ld de,26
            jr z,.m1
            ld de,-26
.m1:        ld hl,(hx)
            add hl,de
            push hl
            ld e,(ix+3)
            ld d,(ix+4)
            call cellat
            dec a
            cp 2
            pop hl
            ret nc                  ; no floor there
            push hl
            dec de
            dec de
            dec de
            call cellat
            pop hl
            or a
            ret nz
            ld (ix+1),l
            ld (ix+2),h
            ret
; ---------------------------------------------------------------- the hand: holds whoever steps on it.  Jump, or strike.  (ix+7) where she stands, from its middle
.hand:      ld a,(ix+9)
            or a
            jr nz,.has
            call .over
            jr nc,.hcut
            ld a,(hinv)
            or a
            jr nz,.hcut
            ld hl,(hx)
            ld e,(ix+1)
            ld d,(ix+2)
            or a
            sbc hl,de
            ld (ix+7),l
            ld (ix+9),1
            ld a,F_LAND
            call sfx
            jr .hcut
.has:       inc (ix+9)
            cp LETGO
            jr c,.holds
            cp OPENS
            ret c
            ld (ix+9),0
            ret
.holds:     push af
            ld a,(hmode)
            or a
            jr nz,.free
            ld a,(ix+7)
            call side_
            ld l,(ix+1)
            ld h,(ix+2)
            add hl,de
            ld (hx),hl
            xor a
            ld (hvx),a
            pop af
            cp PINCH
            jr c,.any
            ld (ix+9),LETGO
            call hurt
            jr .any
.free:      pop af
            ld (ix+9),LETGO
            ret
.any:       ld a,(ix+8)             ; held, any stroke finds it
            or a
            ret nz
            call blade
            ret nc
            ld (ix+9),LETGO
            jp th_cuts
.hcut:      jp th_shots
.over:      ld a,(hmode)            ; C = she stands on it
            or a
            ret nz
            ld hl,(hy)
            ld e,(ix+3)
            ld d,(ix+4)
            call apart
            cp 4
            ret nc
            ld hl,(hx)
            ld de,(bx)
            call apart
            cp 8
            ret
; ----------------------------------------------------------------
; Which way is she?
facing:     ld hl,(bx)
            ld de,(hx)
            call apart
            ld a,(sidebit)
            xor 1
            ld (ix+7),a
            ret
side_:      ld e,a                  ; DE = A
            rla
            sbc a,a
            ld d,a
            ret
; Where is what he has thrown?  -> BC dots to the right, DE rows down, from him
clod:       ld a,(ix+9)
            sub THROWS
            ld e,a
            ld d,0
            ld hl,ARC
            add hl,de
            ld l,(hl)
            ld c,a
            add a,a
            add a,c
            add a,8
            bit 0,(ix+7)
            jr z,.r
            neg
            ld b,$FF
            ld c,a
            jr .d
.r:         ld b,0
            ld c,a
.d:         ld a,l
            neg
            ld e,a
            ld d,$FF
            ret
ARC:        db 14,18,22,25,27,29,31,32,33,33,33,33,32,31,30,28,26,23,20,17,14,10,7,4,1,1
; ================================================================ (IX) is drawn: BC its x, DE the row above the floor
drawn:      ld a,(ix+0)
            dec a
            jr z,.bones
            dec a
            jp z,.skull
            dec a
            jp z,.spider
            cp 5
            jp z,.hand
; ---- the sexton, and what he throws
            ld a,(ix+9)
            cp SINKS
            jr c,.whole
            cp UPAGAIN-2
            ld hl,A_MOUND
            jp c,draw
            xor a
.whole:     cp THROWS-4
            jr c,.leans
            cp THROWS+10
            jr nc,.leans
            push af
            push bc
            push de
            ld l,4
            call .him
            pop de
            pop bc
            pop af
            jr .thrown
.leans:     push af
            push bc
            push de
            ld l,0
            call .him
            pop de
            pop bc
            pop af
.thrown:    cp THROWS
            ret c
            cp LANDS
            ret nc
            push bc
            push de
            call clod
            pop hl
            add hl,de
            ex de,hl
            pop hl
            add hl,bc
            ld b,h
            ld c,l
            ld hl,A_CLOD
            jp draw
.him:       ld a,(ix+7)
            add a,a
            and 2
            add a,l
            ld hl,A_SEXTON
            push ix
            call dr_idx
            pop ix
            ret
; ---- bones
.bones:     ld a,(ix+9)
            or a
            jr nz,.heap
            ld a,(ix+5)
            rrca
            rrca
            and 2
            ld hl,A_WALK
            jp dr_idx
.heap:      cp RATTLES
            ld hl,A_HEAP
            jp c,draw
            bit 0,(ix+5)
            jr z,.shakes
            inc bc
.shakes:    cp RATTLES+10
            jp c,draw
            ld hl,A_RISES
            jp draw
; ---- a skull
.skull:     ld a,(ix+9)
            cp DAZED
            jr nc,.shut
            cp AIMS
            jr nc,.open
            or a
            jr z,.shut
            ld a,(ix+5)             ; it chatters
            and 2
            jr .sk
.open:      ld a,2
            jr .sk
.shut:      xor a
.sk:        ld hl,A_SKULL
            jp dr_idx
; ---- the spider, below its thread
.spider:    ld a,(ix+9)
            or a
            jr z,.body
            push bc
            push de
            add a,3
            srl a
            srl a
            ld l,a                  ; how many pieces
            ex de,hl
            push de
            ld de,-12
            add hl,de
            pop de
            ex de,hl
.thread:    push hl
            ld hl,8
            add hl,de
            ex de,hl
            push bc
            push de
            ld hl,A_THREAD
            push ix
            call draw
            pop ix
            pop de
            pop bc
            pop hl
            dec l
            jr nz,.thread
            pop de
            pop bc
.body:      ld l,(ix+9)
            ld h,0
            add hl,hl
            add hl,de
            ex de,hl
            ld a,(ix+7)
            dec a
            ld a,2
            jr z,.sp                ; coming down: its legs spread
            ld a,(ix+5)
            rrca
            and 2
            jr .sp
.sp:        bit 1,(ix+7)
            jr nz,.sp1
            bit 0,(ix+7)
            jr nz,.sp1
            xor a
.sp1:       ld hl,A_SPIDER
            jp dr_idx
; ---- a hand
.hand:      ld a,(ix+9)
            or a
            jr z,.tips
            cp LETGO
            ld a,2
            jr c,.ha
.tips:      xor a
.ha:        ld hl,A_HAND
            jp dr_idx
            assert $ <= CASTCODE+CASTLEN
