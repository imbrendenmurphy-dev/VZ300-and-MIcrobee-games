; =====================================================================
;  HALCYON: the land, and what is under it.   One of three programs that take turns at $4000 (sea.asm, extra.asm); common.asm is in all
;  $4000 program   $6000 BUF, the picture being made   $7800 the tune and its player   $7A00 the state   $7BD0 GENREAD   $8000 GENBLIT
;  $8E04 the title, drawings and tables that every place wants   $A800 PACK: what only this place wants (pack.asm)   $B800 a sector of words
;  $BA00 cells: what is solid, two bits each   $BE00 who is here, where something happens
;  second upper bank: $B800 and $F800 Merrin's poses (tools/hero.py)
;  $C000 the place, 256 x 224 dots, all of it; in the second upper bank (port $37 = 7) the same two dots further along
;  Another tide, another painting: 32K off the card
; =====================================================================
            include "../build/const.inc"
VRAM        equ $7000
LATCH       equ $6800
SPI         equ $39
SPICS       equ $38
VARS        equ $7B88
r_lba       equ VARS+52
r_sub       equ VARS+57
r_last      equ VARS+58
r_n         equ VARS+60
r_sect      equ VARS+61
STACK       equ $7FF0
GENBLIT     equ $8000
GENREAD     equ $7BD0
BUF         equ $6000
PACK        equ $A800
PACKN       equ 8                   ; sectors
P_PAINT     equ PACK                ; (see pack.asm)
P_FLAGS     equ PACK+2
P_DAY       equ PACK+3
P_NIGHT     equ PACK+4
P_WIND      equ PACK+5
P_NAMES     equ PACK+9              ; two of PLACEN letters
P_WORDS     equ P_NAMES+2*PLACEN    ; dw each:
P_TICK      equ P_WORDS
P_DRAW      equ P_WORDS+2
P_HERE      equ P_WORDS+4
P_FLIP      equ P_WORDS+6
P_RULES     equ P_WORDS+8
P_SPOTS     equ P_WORDS+10
P_PROMPT    equ P_WORDS+12
P_DOORS     equ P_WORDS+14
P_SHOWS     equ P_WORDS+16
P_CHESTF    equ P_WORDS+18
P_CONCH     equ P_WORDS+20
P_COME      equ P_WORDS+22
P_SKIN      equ P_WORDS+24
P_OVER      equ P_WORDS+26
P_NOTE      equ P_WORDS+30            ; the rings of the conch (waves.asm)
P_WAVES     equ P_WORDS+32
P_POSTED    equ P_WORDS+28            ; is there a post we could go over to? (pack.asm)
PF_NIGHTS   equ 1                   ; bits of P_FLAGS: it has a day and a night
PF_IN       equ 2                   ; we are inside: no weather, drips, the conch has no say in day and night
TEXTS       equ $B800               ; a sector: what is being said
CELLS       equ $BA00
WHO         equ $BE00
ZONES       equ WHO+50
SAVEAT      equ BUF+$600
VROWS       equ 56
MOSTX       equ 256-128
MOSTY       equ 224-VROWS
ENTN        equ 9                   ; things and people: 0 what, 1 x, 2 y (their feet), 3 way (1 left), 4 time, 5 state, 6 x at home, 7 y at home, 8 blows it can take
ENTS        equ 12
; what: 1 to 7 people (whose, the pack knows)
T_CHEST     equ 8                   ; to 13
T_BRAM      equ 14                  ; brambles: they burn
T_POST      equ 15                  ; the hook holds there
T_CRAB      equ 16
T_GULL      equ 17
T_HEART     equ 18
T_PEARL     equ 19
T_PUFF      equ 20
T_OWN       equ 21                  ; and more: the pack's own creatures
            include "state.inc"
            include "common.asm"

program:    ld a,$09
            call set_rest
            call loaddata
            ld a,(s_go)
            or a
            jp z,gotitle
            jr come
; a film is over
resume:     call refresh
            ld a,(fclip)
            cp FILM_MOST
            ld a,$AA                ; its last picture goes in its own colours
            call nc,curtain         ; (not at the title: a key would wait for it)
            ld a,$09
            call set_rest
            call loaddata
            ld a,(fclip)
            cp FILM_MOST            ; (those the title shows)
            jp c,gotitle
            jr come
loaddata:   ld a,255
            ld (packof),a
            ld hl,LDATAU*4
            ld de,LDATA
            ld bc,13*256+3
            call sectors
            ld hl,HEROU*4
            ld de,$B800
            ld bc,4*256+7
            call sectors
            ld hl,HEROU*4+4
            ld de,$F800
            ld bc,4*256+7
            call sectors
            ld hl,(LDATA)
            ld de,IDENT
            or a
            sbc hl,de
            jp nz,dead
            ret

; ================================================================ we come to a place
; (s_go) 2: at the area's own spot, else at (s_x), (s_y)
come:       ld sp,STACK
            xor a
            ld (fly),a
            ld (hooked),a
            ld (swing),a
            ld (holdup),a
            ld (pose),a
            ld (hitstop),a
            ld (stillt),a
            ld a,$AA
            call curtain
            ld hl,VRAM+56*32
            ld de,VRAM+56*32+1
            ld bc,31
            ld (hl),$55
            ldir
            ld a,(msgp+1)           ; words that lie in the pack go with it
            cp HIGH(PACK)
            jr c,.keep
            ld hl,0
            ld (msgt),hl
.keep:      call loadpack
            call paint
            ld a,(s_go)
            cp 2
            call z,spot
            ld hl,(s_x)
            ld (hx),hl
            call pickmusic
            call camera
            call compose
            call sweep
            call keep               ; every arrival is written down
            ld a,1
            ld (s_go),a
            ld hl,(s_say)
            ld a,h
            inc a
            jr z,.own
            call talk
            ld hl,$FFFF
            ld (s_say),hl
            jr play
.own:       ld hl,(P_COME)
            call rules
play:
frame:      call pollkeep
            call controls
            ld hl,hitstop            ; a blow that lands holds everything for a moment
            ld a,(hl)
            or a
            jr z,.go
            dec (hl)
            ld a,(pressed)
            and 16
            jr z,.held
            ld (again),a
            jr .held
.go:        call walk
            call act
            call things
.held:      ld hl,s_dev             ; (DEV: nothing hurts)
            bit 1,(hl)
            jr z,.mort
            ld a,(s_most)
            ld (s_hearts),a
.mort:      call daytick
            call c,dusk
            call camera
            call hud
            call sounds
            call compose
framedone:  call present
            ld hl,clock
            inc (hl)
            jr frame
; the title, and what follows its films, is in the pack's place (title.asm)
gotitle:    ld hl,TITLEPU*4
            ld de,PACK
            ld bc,PACKN*256+3
            call sectors
            jp PACK
; what belongs to this place only
loadpack:   ld a,(s_area)
            ld hl,packof
            cp (hl)
            ret z
            ld (hl),a
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld de,PACKU*4
            add hl,de
            ld de,PACK
            ld bc,PACKN*256+3
            jp sectors
; Write the game down
keep:       ld hl,(hx)
            ld (s_x),hl
            jp sv_save

; the area's own place, for this tide, is at the end of its page: (s_x), (s_y)
spot:       ld hl,(WHO+$1FE)
            ld (s_x),hl
            ret
; the sun goes down, or comes up
dusk:       ld a,(P_FLAGS)          ; (not inside: when we come out)
            bit PF_NIGHTS,a
            ret z
            xor a
            ld (s_time),a
            ld (swing),a
            ld hl,s_night
            ld a,(hl)
            xor 1
            ld (hl),a
            call paint
            call pickmusic
            call compose
            call reveal
            xor a
            ld (fields),a
            ld hl,t_dusk
            ld a,(s_night)
            or a
            jr nz,.m
            ld hl,t_dawn
.m:         ld bc,90
            jp message
; Which painting: the area's first, by night two on, and the tide (or whatever else it is that changes here).  All of it off the card
paint:      ld hl,P_FLAGS
            ld a,(s_night)
            bit PF_NIGHTS,(hl)
            jr nz,.n
            xor a                   ; (a cave has no night)
.n:         add a,a
            ld hl,s_tide
            add a,(hl)
            ld l,a                  ; 64 sectors each
            ld h,0
            ld de,(P_PAINT)
            add hl,de
            ld h,l
            ld l,0
            srl h
            rr l
            srl h
            rr l
            ld de,PAINTU*4
            add hl,de
            push hl
            ld de,$C000
            ld bc,28*256+3
            call sectors
            pop hl
            ld de,28
            add hl,de
            push hl
            ld de,$C000
            ld bc,28*256+7
            call sectors
            pop hl
            ld de,28
            add hl,de
            ld de,CELLS
            ld bc,3*256+3
            call sectors
            ; ---- who is here (or still here: inside, what changes about us changes nothing about them)
            ld a,(keepent)
            or a
            jr nz,.kept
            ld hl,ent
            ld de,ent+1
            ld bc,ENTN*ENTS-1
            ld (hl),0
            ldir
            ld hl,WHO
            ld ix,ent
            ld b,(hl)
            inc hl
            inc b
            jr .next
.one:       push bc
            push hl
            inc hl
            inc hl
            inc hl
            ld a,(hl)               ; only if ...?  (120, by itself: always)
            call holds
            pop hl
            jr z,.not
            ld a,(hl)
            ld (ix+0),a
            inc hl
            ld a,(hl)
            ld (ix+1),a
            ld (ix+6),a
            inc hl
            ld a,(hl)
            ld (ix+2),a
            ld (ix+7),a
            dec hl
            dec hl
            ld (ix+8),1
            ld (ix+4),40
            ld de,ENTN
            add ix,de
.not:       ld de,4
            add hl,de
            pop bc
.next:      djnz .one
.kept:      ld a,F_ANCHOR
            call flagat
            and (hl)
            jr z,.light
            ld a,1
.light:     ld (heavy),a
            ld hl,(P_HERE)
jphl:       jp (hl)

; ================================================================ rules (tools/story.py): who says and does what
; Flag A -> (HL), A its bit
flagat:     ld c,a
            rrca
            rrca
            rrca
            and 15
            ld e,a
            ld d,0
            ld hl,FLAGB
            add hl,de
            ld l,(hl)
            ld h,HIGH(S)
            ld a,c
            and 7
            ld b,a
            inc b
            ld a,128
.r:         rlca
            djnz .r
            ret
FLAGB:      db LOW(s_flags),LOW(s_flags2)
            db LOW(s_more),LOW(s_more+1),LOW(s_more+2),LOW(s_more+3),LOW(s_more+4),LOW(s_more+5),LOW(s_more+6)
            db LOW(s_more+7),LOW(s_more+8),LOW(s_more+9),LOW(s_more+10),LOW(s_more+11),LOW(s_more+12)
; Does condition A hold?  NZ = yes.  128 more: if it does not.  HL: what comes after it
holds:      push bc
            push af
            and 127
            cp 120
            jr nc,.more
            push hl
            call flagat
            and (hl)
            pop hl
            jr .is
.more:      sub 120
            jr nz,.m1
            inc a                   ; 120: always
            jr .is
.m1:        dec a
            ld a,(s_night)          ; 121
            jr z,.is
            pop af
            push af
            and 127
            sub 122
            ld a,(s_tide)           ; 122
            jr z,.is
            pop af
            push af
            and 127
            sub 123
            jr nz,.m2
            ld a,(pearls)           ; 123 n: that many pearls
            cp (hl)
            inc hl
            ccf
            sbc a,a
            jr .is
.m2:        dec a
            ld a,(s_bag)            ; 124: a soupfish
            jr z,.is
            push hl                 ; 125: no creature is left here
            ld hl,ent
            ld de,ENTN
            ld b,ENTS
.c:         ld a,(hl)
            cp T_CRAB
            jr c,.cn
            cp T_HEART
            jr c,.some
            cp T_OWN
            jr nc,.some
.cn:        add hl,de
            djnz .c
            ld a,1
            jr .c1
.some:      xor a
.c1:        pop hl
.is:        or a
            jr z,.z
            ld a,1
.z:         ld b,a
            pop af
            rlca
            and 1
            xor b
            pop bc
            ret
; HL = a list of rules: db length, conditions, 255, dw words ($FFFF none), deeds, 0.  The first that fits is carried out; 0 ends the list: then C
rules:      ld a,(hl)
            or a
            scf
            ret z
            push hl
            inc hl
.c:         ld a,(hl)
            inc hl
            cp 255
            jr z,.do
            call holds
            jr nz,.c
            pop hl
            ld e,(hl)
            ld d,0
            add hl,de
            jr rules
.do:        pop de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (rulep),hl
            ex de,hl
            ld a,h
            inc a
            call nz,talk
.deed:      ld hl,(rulep)
            ld a,(hl)
            inc hl
            ld (rulep),hl
            or a
            ret z
            add a,a
            ld e,a
            ld d,0
            ld hl,DEEDS-2
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            call jphl
            jr .deed
; the next byte, the next word of the rule
rbyte:      ld hl,(rulep)
            ld a,(hl)
            inc hl
            ld (rulep),hl
            ret
rword:      ld hl,(rulep)
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (rulep),hl
            ex de,hl
            ret
DEEDS:      dw d_set,d_clear,d_pearls,d_gift,d_film,d_heart,d_again,d_warp,d_keep,d_say,d_song,d_bag,d_sleep,d_look,d_own,d_heal,d_filmto,d_tide
d_set:      call rbyte
            call flagat
            or (hl)
            ld (hl),a
            ret
d_clear:    call rbyte
            call flagat
            cpl
            and (hl)
            ld (hl),a
            ret
d_pearls:   call rbyte
            ld hl,pearls
            add a,(hl)
            cp 100
            jr c,.p
            ld a,99
.p:         ld (hl),a
            ret
d_gift:     call rbyte              ; a flag, a drawing, words: we hold it up
            call flagat
            or (hl)
            ld (hl),a
            call rword
            ld (holdp),hl
            call rword
            push hl
            ld a,1
            ld (holdup),a
            xor a
            ld (way),a
            call compose
            call heldup
            call present
            ld a,SONG_FOUND
            ld hl,muson
            bit 0,(hl)
            call nz,fanfare
            pop hl
            call talk
            xor a
            ld (holdup),a
d_keep:     jp keep
d_film:     call rbyte              ; which, and what is said after it
            push af
.w:         call rword
            ld (s_say),hl
            ld a,1
            ld (s_go),a
            call keep
            pop af
            jp go_film
d_filmto:   call rbyte              ; which, where we are after it, the tide there, and what is said
            push af
            call rbyte
            ld (s_area),a
            call rword
            ld (hx),hl
            call rbyte
            ld (s_tide),a
            jr d_film.w
d_tide:     call rbyte
            ld (s_tide),a
            ret
d_heart:    ld hl,s_most
            ld a,(hl)
            cp MOSTH
            jr nc,d_heal
            inc (hl)
d_heal:     ld a,(s_most)
            ld (s_hearts),a
            ret
d_again:    ld a,$AA                ; everything anew: somebody has moved
            call curtain
            call paint
            call compose
            jp sweep
d_warp:     call rbyte
            ld (s_area),a
            call rword
            ld (s_x),hl
            call rbyte
            ld (s_tide),a
            jp come
d_say:      call rword
            jp talk
d_song:     call rbyte
            ld hl,muson
            bit 0,(hl)
            ret z
            jp fanfare
d_bag:      xor a
            ld (s_bag),a
            ret
d_sleep:    ld hl,s_night           ; till the morning, or till the stars are out
            ld a,(hl)
            xor 1
            ld (hl),a
            xor a
            ld (s_time),a
            call d_heal
            ld a,1
            ld (s_tide),a
            ld hl,(hx)
            ld (s_x),hl
            jp come
d_look:     ld b,3                  ; the whole world, from up here
            jp extra
d_own:      call rword              ; the pack knows
            jp (hl)
heldup:     ld a,(holdup)
            or a
            ret z
            ld iy,(holdp)
            ld a,(hx)
            ld c,a
            ld a,(hy)
            sub 13
            ld b,a
            jp put

; ---------------------------------------------------------------- the conch: the sea goes out, or comes back
conch:      ld a,(s_flags)
            bit F_CONCH,a
            ret z
            xor a
            ld (swing),a
            ld (moving),a
            inc a
            ld (pose),a
            call compose
            call present
            ld a,F_HOME             ; more songs than one?  Then: which
            call flagat
            and (hl)
            jp z,.tide
            ld hl,t_songs
            ld de,panwant
            ld bc,32
            ldir
            ld b,60                 ; (as long as it takes: the old one again is quick)
.ask:       push bc
            call panfind
            call present
            ld hl,clock
            inc (hl)
            call present
            ld hl,clock
            inc (hl)
            call controls
            pop bc
            ld a,(pressed)
            and 63
            jr nz,.key
            djnz .ask
.no:        xor a
            ld (pose),a
            ld (waves),a
            ret
.key:       bit 4,a
            jr nz,.no
            and $21                 ; up, or RETURN again: the tide
            jr nz,.tide
            ld a,(pressed)
            bit 1,a
            jr nz,.home
            bit 2,a
            ld a,F_SUN
            jr nz,.sun
            ld a,F_STILL
            call flagat
            and (hl)
            jr z,.no
            ld a,SONG_STILL         ; ---- all is still
            call song
            call wide
            ld a,150
            ld (stillt),a
            ld hl,t_still
            jr .said
.sun:       call flagat             ; ---- the sun and the moon change places
            and (hl)
            jr z,.no
            ld a,(P_FLAGS)
            bit PF_NIGHTS,a
            jr z,.no
            ld a,SONG_SUN
            call song
            jp dusk
.home:      ld a,SONG_HOME          ; ---- home, boat and all
            call song
            call wide
            xor a
            ld (s_area),a
            ld (s_isle),a           ; (the boat too: one sails from there next)
            inc a
            ld (s_tide),a
            inc a
            ld (s_go),a
            jp come
.said:      push hl
            call .no
            pop hl
            ld bc,90
            jp message
.tide:      ld a,(s_tide)
            ld b,a
            ld a,SONG_FLOW          ; (at high water the ebb, which is the one before it)
            sub b
            call song
            ld hl,(P_CONCH)         ; is there somebody here whom it wakes?
            call rules
            jp nc,.no
            ld hl,(P_FLIP)          ; does the sea hear it in here?
            jp (hl)
song:       ld b,a
            ld a,2
            ld (waves),a
            ld a,(muson)
            or a
            ret z
            ld a,b
            jp fanfare
; (a place where the conch does nothing)
nothing:    call wide
            ld hl,t_deaf
            ld bc,60
            jp message
tideturn:   call flip
            ld a,(washed)
            or a
            ld hl,t_washed
            jp nz,talk
            ld hl,t_ebb
            ld a,(s_tide)
            or a
            jr z,.w
            ld hl,t_flow
.w:         ld bc,90
            jp message
; the other painting.  (washed): there is no ground under us any more, and we are back where this place begins
flip:       ld hl,s_tide
            ld a,(hl)
            xor 1
            ld (hl),a
            ld a,(P_FLAGS)
            and 1<<PF_IN
            ld (keepent),a
            call paint
            xor a
            ld (keepent),a
            ld a,(hx)               ; is there still ground under us?
            ld c,a
            ld a,(hy)
            ld b,a
            call standable
            ld a,0
            jr z,.dry
            call spot
            ld hl,(s_x)
            ld (hx),hl
            inc a
.dry:       ld (washed),a
            call camera
            call compose
            call reveal
            xor a
            ld (fields),a
            ret

; ---------------------------------------------------------------- the view: BUF from the island, then everybody, the farthest up first
compose:    ld a,(camy)
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(camx)
            ld c,a
            rrca
            rrca
            and 63
            ld e,a
            ld d,$C0
            add hl,de
            ld a,3
            bit 1,c
            jr z,.b
            ld a,7
.b:         out ($37),a
            ld de,BUF
            exx
            ld b,VROWS
            exx
.row:       call ldi32
            ld a,l
            add a,32
            ld l,a
            jr nc,.s1
            inc h
.s1:        exx
            ld a,b
            and 3
            exx
            call z,pollfs
            exx
            dec b
            exx
            jp nz,.row
            ld a,3
            out ($37),a
            ; ---- in order of their feet
            xor a
            ld (doney),a
.who:       ld ix,ent
            ld bc,ENTS*256+255
            ld e,255                ; E = the lowest y not yet drawn, C = whose
.l:         ld a,(ix+0)
            or a
            jr z,.no
            ld a,(ix+5)             ; (drawn already?)
            rla
            jr c,.no
            ld a,(ix+2)
            cp e
            jr nc,.no
            ld e,a
            ld a,ENTS
            sub b
            ld c,a
.no:        push de
            ld de,ENTN
            add ix,de
            pop de
            djnz .l
            ld a,(doney)            ; is it our turn?
            or a
            jr nz,.not
            ld a,(hy)
            cp e
            jr nc,.not
            push bc
            call drawhero
            pop bc
            ld a,1
            ld (doney),a
            jr .who
.not:       ld a,c
            inc a
            jr z,.end
            dec a
            call entat
            set 7,(ix+5)
            call drawent
            jr .who
.end:       ld a,(doney)
            or a
            call z,drawhero
            ld ix,ent
            ld b,ENTS
            ld de,ENTN
.c:         res 7,(ix+5)
            add ix,de
            djnz .c
            call drawspark
            call drawrope
            ld hl,(P_OVER)          ; what lies over it all
            jp (hl)
entat:      ld ix,ent
            or a
            ret z
            ld de,ENTN
.l:         add ix,de
            dec a
            jr nz,.l
            ret
; Drawing IY, its middle at C, its feet at B, on the island; not at all if it is out of the picture
put:        ld a,(iy+0)             ; cells, and one spare
            dec a
            add a,a
            ld e,a
            ld l,c
            ld h,0
            ld d,h
            or a
            sbc hl,de
            ld a,(camx)
            ld e,a
            or a
            sbc hl,de
            ld a,h
            or a
            jr z,.r
            inc a
            ret nz
            bit 7,l
            ret z
            jr .x
.r:         bit 7,l
            ret nz
.x:         ld a,l
            and $FE
            ld e,a
            ld a,b
            sub (iy+1)
            ld l,a
            ld h,0
            jr nc,.u
            dec h
.u:         ld a,(camy)
            ld c,a
            ld b,0
            or a
            sbc hl,bc
            ld a,h
            or a
            jr z,.d
            inc a
            ret nz
            ld a,l
            cp 224
            ret c
            jr .y
.d:         ld a,l
            cp VROWS
            ret nc
.y:         ld b,l
            ld c,e
            push ix
            push iy
            pop ix
            call sprite
            pop ix
            ret
; HL = the address of a drawing in a table, plus 2 A -> IY
pick:       add a,a
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            push de
            pop iy
            ret
; Merrin: pose, shield, blade and the arc it leaves.  What is higher up than Merrin is drawn first
drawhero:   ld a,(hurt)             ; hurt: it blinks
            and 2
            ret nz
            ld a,(swing)
            or a
            jr nz,.blow
            ld a,(holdup)
            ld b,a
            ld a,(pose)
            or b
            jp nz,.special
            ld a,(way)
            cp 1                    ; from behind the shield is mostly hidden
            call z,drawshield
            ld a,(moving)
            or a
            jr z,.p
            ld a,(steps)            ; step, stand, step, stand: three pictures each
            ld hl,GAIT
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
.p:         call drawpose
            ld a,(way)
            cp 1
            call nz,drawshield
            ld a,(charge)           ; ready for the blow all round: it glints
            cp CHARGED
            ret c
            ld a,(clock)
            and 4
            ret z
            ld a,(hx)
            add a,7
            ld c,a
            ld a,(hy)
            sub 10
            ld b,a
            jp drawspark.at
.blow:      ld a,(blade)
            cp 5
            jr c,.front
            call drawarc
            call drawblade
            ld a,(bpose)
            jr drawpose
.front:     call drawarc
            ld a,(bpose)
            call drawpose
            jr drawblade
.special:   ld a,(pose)
            xor 1                   ; the conch, or something held up
            ld hl,A_HERO2
            call pick
            ld a,(hx)
            ld c,a
            ld a,(hy)
            ld b,a
            jp put
; pose A of the way we look
drawpose:   ld b,a
            ld a,(way)
            ld c,a
            add a,a
            add a,a
            add a,c
            add a,b
            ld hl,A_HERO
            call pick
            ld a,(hx)
            ld c,a
            ld a,(hy)
            ld b,a
            ld a,7                  ; the poses are in the second upper bank
            out ($37),a
            call put
            ld a,3
            out ($37),a
            ret
drawblade:  ld a,(blade)
            ld b,a
            ld hl,A_BLADE
            call pick
            ld a,b
            ld hl,BLADEAT
; IY at our feet, and by as much away from them as the A-th pair of HL says
byus:       add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hx)
            add a,(hl)
            ld c,a
            inc hl
            ld a,(hy)
            add a,(hl)
            ld b,a
            jp put
drawarc:    ld a,(arc)              ; 0 none, 1 broad, 2 thin
            or a
            ret z
            dec a
            ld b,a
            ld a,(way)
            add a,a
            add a,b
            ld b,a
            ld hl,A_ARC
            call pick
            ld a,b
            ld hl,ARCAT
            jr byus
; the shield is before us when we stand (then it helps), and by our side when we walk
drawshield: ld a,(s_flags)
            bit F_SWORD,a
            ret z
            ld a,(way)
            ld b,a
            cp 2
            jr c,.v
            ld a,(moving)           ; walking sideways it would hide the arms
            or a
            ret nz
.v:         ld a,b
            or a
            jr z,.f
            ld a,1
.f:         ld hl,A_SHIELD
            call pick
            ld a,(moving)
            or a
            ld a,b
            jr z,.up
            add a,4
.up:        ld hl,SHIELDAT
            jr byus
SHIELDAT:   db 1,-1, -4,-3, -5,-2, 5,-2, 5,-1, -5,-2, -2,-1, 2,-1
GAIT:       db 1,1,1,0,0,0,2,2,2,0,0,0
drawspark:  ld hl,sparkt            ; where a blow landed
            ld a,(hl)
            or a
            ret z
            dec (hl)
            ld bc,(sparkx)
.at:        ld iy,S_SPARK
            jp put
SWAT:       db 0,6, 0,-10, -12,-3, 12,-3
drawent:    ld a,(ix+0)
            cp T_OWN
            jr c,.ours
            ld hl,(P_DRAW)
            jp (hl)
.ours:      ld c,(ix+1)
            ld b,(ix+2)
            cp T_HEART
            jr nc,.small
            cp T_CRAB
            jr c,.still
            ld hl,(P_SKIN)
            jr z,.crab
            ld a,b                  ; a gull: up in the air
            sub 7
            ld b,a
            ld a,(clock)
            add a,(ix+6)
            rrca
            rrca
            and 1
            add a,3
            jr .got
.crab:      ld a,(ix+5)
            and 127
            ld a,2
            jr nz,.got
            ld a,(clock)
            rrca
            rrca
            and 1
.got:       push bc
            call pick
            pop bc
            jp put
.small:     sub T_HEART
            ld hl,A_SMALL
            jr .got
.still:     cp T_CHEST
            jr c,.man
            cp T_BRAM
            jr nc,.man
            push bc
            call chestflag          ; open, if we have what was in it
            and (hl)
            pop bc
            ld a,3
            jr z,.box
            inc a
.box:       ld hl,A_SMALL
            jr .got
.man:       dec a
            ld hl,(P_SHOWS)
            push bc
            call pick
            pop bc
            ld a,d                  ; (somebody who is part of the painting)
            or a
            ret z
            jp put
chestflag:  sub T_CHEST
            ld e,a
            ld d,0
            ld hl,(P_CHESTF)
            add hl,de
            ld a,(hl)
            jp flagat
; the rope from us to the post
drawrope:   ld a,(fly)
            or a
            jp nz,heldup
            ld a,(hooked)
            or a
            ret z
            ld hl,(hookx)           ; L = x, H = y
            cp 3
            jr nc,.across
            ld a,(camx)             ; ---- up or down
            ld c,a
            ld a,l
            sub c
            rrca
            rrca
            and 31
            ld c,a
            ld a,(camy)
            ld e,a
            ld a,h
            sub 6
            sub e
            call .in
            ld b,a
            ld a,(hy)
            sub 8
            sub e
            call .in
            cp b
            jr nc,.o
            ld d,a
            ld a,b
            ld b,d
.o:         sub b                   ; from row B, A rows
            ret z
            ld d,a
            ld a,b
            call rowof
            ld b,0
            add hl,bc
            ld b,d
            ld de,32
.v:         ld a,(hl)
            and $C3
            or $14
            ld (hl),a
            add hl,de
            djnz .v
            ret
.in:        cp 200                  ; off the picture?
            jr c,.i1
            xor a
.i1:        cp VROWS
            ret c
            ld a,VROWS-1
            ret
.across:    ld a,(camy)
            ld e,a
            ld a,(hy)
            sub 7
            sub e
            cp VROWS
            ret nc
            ld d,a
            ld a,(camx)
            ld e,a
            ld a,l
            sub e
            call .cx
            ld b,a
            ld a,(hx)
            sub e
            call .cx
            cp b
            jr nc,.o2
            ld c,a
            ld a,b
            ld b,c
.o2:        sub b
            ret z
            ld c,b
            ld b,a
            ld a,d
            call rowof
            ld d,0
            ld e,c
            add hl,de
.h:         ld (hl),$55
            inc hl
            djnz .h
            ret
.cx:        cp 192
            jr c,.c1
            xor a
.c1:        cp 128
            jr c,.c2
            ld a,127
.c2:        rrca
            rrca
            and 31
            ret
rowof:      ld l,a                  ; row A of the picture -> HL
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h
            add a,HIGH(BUF)
            ld h,a
            ret
; The new picture comes up from the bottom, 4 rows at each sync: so the sea goes
; the song goes out over what is, and changes nothing one sees
wide:       call compose
; BUF comes to the screen: with the rings of the conch, or from below
reveal:     ld a,(waves)
            or a
            jr z,sweep
            ld hl,(P_WAVES)
            call jphl
            xor a
            ld (waves),a
            ld (pose),a
            ret
sweep:      call pollfs             ; (one that began a while ago is no good)
            ld a,14
.l:         dec a
            push af
            ld l,a                  ; row 4 A
            ld h,0
            ld b,7
.s:         add hl,hl
            djnz .s
            push hl
            ld de,BUF
            add hl,de
            ex de,hl
            pop hl
            ld bc,VRAM
            add hl,bc
            ex de,hl
.w:         call pollfs
            jr z,.w
            call ldi32
            call ldi32
            call ldi32
            call ldi32
            pop af
            or a
            jr nz,.l
            ret

; ---------------------------------------------------------------- keys and joystick 1
; held, pressed: 0 up, 1 down, 2 left, 3 right, 4 SPACE, 5 the conch, 6 the chart, 7 the tune
controls:   call getkeys
            ld a,(held)
            cpl
            and e
            ld (pressed),a
            rla
            jr nc,.k
            ld a,(muson)
            xor 1
            ld (muson),a
.k:         ld a,e
            ld (held),a
            ret
getkeys:    ld e,0
            ld a,($68EF)
            bit 5,a                 ; M
            jr nz,.k1
            set 2,e
.k1:        bit 3,a                 ; ,
            jr nz,.k2
            set 3,e
.k2:        bit 4,a                 ; SPACE
            jr nz,.k3
            set 4,e
.k3:        ld a,($68FE)
            bit 4,a                 ; Q
            jr nz,.k3b
            set 0,e
.k3b:       bit 0,a                 ; T
            jr nz,.k4
            set 7,e
.k4:        ld a,($68FD)
            bit 4,a                 ; A
            jr nz,.k5
            set 1,e
.k5:        ld a,($68BF)
            bit 2,a                 ; RETURN
            jr nz,.k6
            set 5,e
.k6:        ld a,($68FB)
            bit 3,a                 ; C
            jr nz,.k7
            set 6,e
.k7:        ld a,(joyok)
            or a
            ret z
            in a,($2C)              ; joystick 1 (active low)
            cpl
            and 15
            or e
            ld e,a
            in a,($2E)              ; fire from here only: $2C has both buttons in one
            cpl
            and 16
            or e
            ld e,a
            in a,($2D)              ; its second button is the conch
            cpl
            and 16
            add a,a
            or e
            ld e,a
            ret

; ---------------------------------------------------------------- where can one stand?
; C, B = x, y -> A = what is there: 0 free, 1 solid, 2 deep, 3 deep, but one can walk on the bottom if one is heavy
cell:       ld a,b
            and $FC
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld a,c
            rrca
            rrca
            rrca
            rrca
            and 15
            or l
            ld l,a
            ld a,h
            add a,HIGH(CELLS)
            ld h,a
            ld a,c
            rrca
            rrca
            and 3
            ld e,a
            ld a,(hl)
            inc e
.s:         rlca
            rlca
            dec e
            jr nz,.s
            and 3
            ret
; C, B: may feet be there?  Z = yes
standable:  push bc
            ld a,c
            sub 4
            ld c,a
            call .free
            jr nz,.no
            pop bc
            push bc
            ld a,c
            add a,3
            ld c,a
            call .free
.no:        pop bc
            ret
.free:      dec b
            call cell
            inc b
            cp 3
            jr z,.deep
            or a
            ret
.deep:      ld a,(heavy)
            xor 1
            ret
; what happens at C, B?  -> A, 0 nothing
zoneat:     push bc
            ld a,c
            rrca
            rrca
            and 63
            ld d,a
            ld a,b
            rrca
            rrca
            and 63
            ld e,a
            ld hl,ZONES
            ld b,(hl)
            inc hl
            inc b
            jr .n
.l:         push hl
            ld c,(hl)
            inc hl
            ld a,d
            cp (hl)
            inc hl
            jr c,.no
            ld a,e
            cp (hl)
            inc hl
            jr c,.no
            ld a,d
            cp (hl)
            inc hl
            jr nc,.no
            ld a,e
            cp (hl)
            jr nc,.no
            pop hl
            ld a,c
            pop bc
            ret
.no:        pop hl
            ld a,l
            add a,5
            ld l,a
.n:         djnz .l
            pop bc
            xor a
            ret

; ---------------------------------------------------------------- we walk
; way: 0 down, 1 up, 2 left, 3 right
walk:       ld hl,hurt
            ld a,(hl)
            or a
            jr z,.w
            dec (hl)
.w:         ld a,(fly)
            or a
            jp nz,flying
            ld a,(hooked)
            or a
            jp nz,pulled
            ld a,(swing)
            or a
            jp nz,blowstep
            ld hl,charge            ; the sword held after a blow: then let go, and it goes all round
            ld a,(hl)
            or a
            jr z,.free
            ld a,(held)
            and 16
            jr z,.let
            ld a,(hl)
            cp CHARGED
            jr nc,.free
            inc (hl)
            cp CHARGED-1
            ld a,FX_READY
            call z,sfx
            jr .free
.let:       ld a,(hl)
            ld (hl),0
            cp CHARGED
            jr c,.free
            ld a,2
            ld (blow),a
            ld a,(way)
            ld (oldway),a
            jp blowstart
.free:      ld a,(held)
            and 15
            ld (moving),a
            jr nz,.steps
            ld (steps),a
            ret
.steps:     ld hl,steps
            inc (hl)
            ld b,a
            ld a,(hl)
            cp 12
            ld a,b
            jr c,.st
            ld (hl),0
.st:
            ld d,a
            ld a,(clock)            ; four rows in three pictures
            and 3
            cp 1
            ld e,1
            jr nz,.r
            inc e
.r:         bit 0,d
            jr z,.d
            ld a,1
            ld (way),a
            ld a,e
            neg
            ld e,a
            jr .v
.d:         bit 1,d
            jr z,.h
            xor a
            ld (way),a
.v:         push de
            ld a,(hx)
            ld c,a
            ld a,(hy)
            add a,e
            ld b,a
            call try
            pop de
.h:         ld e,-2
            ld a,2
            bit 2,d
            jr nz,.s
            bit 3,d
            ret z
            ld e,2
            inc a
.s:         ld (way),a
            ld a,(hy)
            ld b,a
            ld a,(hx)
            add a,e
            ld c,a
            jp try
; on the wind, from a vent on: it sets us down where there is ground
flying:     ld hl,fly
            inc (hl)
            ld a,(flyx)
            ld hl,hx+0
            add a,(hl)
            ld c,a
            ld a,(flyy)
            ld hl,hy+0
            add a,(hl)
            ld b,a
            dec b
            call cell
            inc b
            dec a
            jr z,.wall
            ld a,c
            ld (hx),a
            ld a,b
            ld (hy),a
            ld a,(fly)
            cp 5
            ret c
            dec b
            call zoneat
            inc b
            cp Z_VENT
            ret z
            call standable
            ret nz
.down:      xor a
            ld (fly),a
            ld (holdup),a
            ret
.wall:      ld hl,(flyat)
            ld (hx),hl
            jr .down
; are we on a vent, with the sailcloth?
vent:       ld a,F_SAIL
            call flagat
            and (hl)
            ld hl,t_vent
            ld bc,40
            jp z,message
            ld hl,P_WIND
            ld a,(s_tide)
            or a
            jr z,.w
            inc hl
            inc hl
.w:         ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            or h                    ; no wind now
            ret z
            ld (flyx),hl
            ld hl,(hx)
            ld (flyat),hl
            ld hl,S_CLOTH
            ld (holdp),hl
            ld a,1
            ld (fly),a
            ld (holdup),a
            xor a
            ld (swing),a
            ld (charge),a
            ld (way),a
            ld a,FX_GUST1
            jp sfx
; the hook: is there a post straight before us, 16 to 90 dots away?  Z = yes, and off we go
posted_:    ld hl,(P_POSTED)
            jp (hl)
; it pulls us there
pulled:     ld a,1
            ld (moving),a
            ld hl,(hookx)           ; L, H = the post
            ld a,(hooked)
            cp 3
            jr nc,.side
            ld b,a
            ld a,l
            ld (hx),a
            ld a,b
            dec a
            jr nz,.up
            ld a,(hy)
            add a,3
            ld b,a
            ld a,h
            sub 7
            cp b
            jr nc,.y
            jr .yend
.up:        ld a,(hy)
            sub 3
            ld b,a
            ld a,h
            add a,7
            cp b
            jr c,.y
.yend:      ld (hy),a
            jr .end
.y:         ld a,b
            ld (hy),a
            ret
.side:      ld b,a
            ld a,h
            ld (hy),a
            ld a,b
            cp 4
            jr nz,.left
            ld a,(hx)
            add a,4
            ld b,a
            ld a,l
            sub 12
            cp b
            jr nc,.x
            jr .xend
.left:      ld a,(hx)
            sub 4
            ld b,a
            ld a,l
            add a,12
            cp b
            jr c,.x
.xend:      ld (hx),a
.end:       xor a
            ld (hooked),a
            ret
.x:         ld a,b
            ld (hx),a
            ret
; ---------------------------------------------------------------- a blow: seven pictures, from one side to the other; the next one comes back the other way
; (swing) = which picture (0 none), (blow) = 0 forehand, 1 backhand, 2 all round
CHARGED     equ 16
blowstart:  ld a,1
.at:        ld (swing),a
            xor a
            ld (again),a
            ld (moving),a
            ld a,FX_SWING
            call sfx
            jr blowshow
blowstep:   ld hl,swing
            inc (hl)
            ld a,(blow)
            cp 2
            jr z,.round
            ld a,(hl)
            cp 6                    ; asked for another?  Then it follows on
            jr c,blowshow
            ld a,(again)
            or a
            jr nz,.next
            ld a,(hl)
            cp 8
            jr c,blowshow
            ld (hl),0
            ret
.next:      ld a,(blow)
            xor 1
            ld (blow),a
            ld a,1                  ; still held?  It may yet become the great one
            ld (charge),a
            ld a,2
            jr blowstart.at
.round:     ld a,(hl)
            cp 11
            jr c,blowshow
            ld (hl),0
            ld a,(oldway)
            ld (way),a
            ret
; what this picture of it looks like -> (blade) which way it points, 0 east and on with the clock; (bpose); (arc)
blowshow:   ld a,(blow)
            cp 2
            jr z,.round
            ld a,(swing)
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,BLOWS-3
            add hl,de
            ld b,(hl)
            inc hl
            ld a,(hl)
            ld (bpose),a
            inc hl
            ld a,(hl)
            ld (arc),a
            ld a,(way)              ; to the right it goes the other way about: always from above
            ld e,a
            ld hl,AHEAD
            add hl,de
            cp 3
            ld a,(blow)
            jr nz,.w
            xor 1
.w:         or a
            ld a,b
            jr z,.f
            neg
.f:         add a,(hl)
            and 7
            ld (blade),a
            ld a,(swing)            ; and we lean into it
            cp 3
            ret nz
            ld a,(way)
            add a,a
            ld e,a
            ld hl,LUNGE
            add hl,de
            ld a,(hx)
            add a,(hl)
            ld c,a
            inc hl
            ld a,(hy)
            add a,(hl)
            ld b,a
            jp try
.round:     ld a,(oldway)
            ld e,a
            ld d,0
            ld hl,AHEAD
            add hl,de
            ld a,(swing)
            add a,(hl)
            dec a
            and 7
            ld (blade),a
            ld e,a
            ld hl,WAYOF
            add hl,de
            ld a,(hl)
            ld (way),a
            ld a,4
            ld (bpose),a
            ld a,1
            ld (arc),a
            ret
AHEAD:      db 2,6,4,0
WAYOF:      db 3,0,0,2,2,1,1,3
LUNGE:      db 0,1, 0,-1, -2,0, 2,0
BLOWS:      db 2,3,0, 1,3,0, 0,4,1, -1,4,1, -1,4,2, -2,4,0, -2,4,0
; go to C, B if one can
try:        call standable
            ret nz
            call bump
            ret nz
            ld a,c
            ld (hx),a
            ld a,b
            ld (hy),a
            ret
; people and chests are in the way, unless we are in them already.  NZ = one is
bump:       ld ix,ent
            ld l,ENTS
.l:         ld a,(ix+0)
            dec a
            cp T_CRAB-1
            jr nc,.no
            ld a,(ix+1)
            sub c
            call abs
            cp 10
            jr nc,.no
            ld a,(ix+2)
            sub b
            call abs
            cp 5
            jr nc,.no
            or 1
            ret
.no:        ld de,ENTN
            add ix,de
            dec l
            jr nz,.l
            xor a
            ret
abs:        ret nc
            neg
            ret
camera:     ld a,(hx)               ; we are in the middle, unless the island ends
            sub 64
            jr nc,.x
            xor a
.x:         cp MOSTX
            jr c,.x1
            ld a,MOSTX
.x1:        and $FE
            ld (camx),a
            ld a,(hy)
            sub 34
            jr nc,.y
            xor a
.y:         cp MOSTY
            jr c,.y1
            ld a,MOSTY
.y1:        ld (camy),a
            ret

; ---------------------------------------------------------------- what the keys do
act:        ld a,(fly)
            ld hl,hooked
            or (hl)
            ret nz
            ld a,(hx)               ; where are we?
            ld c,a
            ld a,(hy)
            dec a
            ld b,a
            call zoneat
            ld hl,zone
            ld b,(hl)
            ld (hl),a
            cp Z_VENT
            jp z,vent
            cp Z_DOOR
            jr c,.keys
            cp Z_SPOT
            jr nc,.keys
            cp b                    ; (we have stood in it for a while)
            jp nz,door
.keys:      ld a,(pressed)
            bit 5,a
            jp nz,conch
            bit 6,a
            ld b,2
            jp nz,extra
            and 16
            ret z
            ld a,(swing)
            or a
            jr z,.first
            ld (again),a
            ret
.first:     call facing             ; somebody to talk to, a chest, a post?
            jr nz,.zone
            ld a,(ix+0)
            cp T_BRAM
            jr nc,.zone
            ld hl,(P_RULES)
.rule:      dec a
            add a,a
            ld e,a
            ld d,0
            add hl,de
            ld a,(hl)
            inc hl
            ld h,(hl)
            ld l,a
            jp rules
.zone:      ld a,(zone)
            cp Z_BOAT
            jp z,board
            cp Z_FISH
            jr z,.fish
            sub Z_SPOT-1
            jr c,.cut
            jr z,.cut
            cp 11
            ld hl,(P_SPOTS)
            jr c,.rule
.cut:       call posted_             ; the hook pulls us over
            jr nz,.blow
            ld (hookx),hl
            ld (charge),a
            ld a,(way)
            inc a
            ld (hooked),a
            ld a,FX_HOOK
            jp sfx
.blow:
            ld a,(s_flags)
            bit F_SWORD,a
            ret z
            ld a,1
            ld (charge),a
            dec a
            ld (blow),a
            jp blowstart
.fish:      ld a,(s_flags2)
            bit F2_ROD,a
            ld hl,t_norod
            jp z,talk
            ld b,0
; the third program: B = 0 fishing, 2 the chart, 3 the whole world from the lamp.  It comes back here
extra:      ld a,b
            ld (s_mode),a
            ld a,1
            ld (s_back),a
            ld (s_go),a
            call keep
            ld a,2
            ld sp,STACK
            jp nextprog
; a door (A): db condition, area, dw where, db tide (2 as it is, 3 as it was outside), dw what is said if it does not open, db 0
door:       sub Z_DOOR
            add a,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,(P_DOORS)
            add hl,de
            ld a,(hl)
            inc hl
            call holds
            jr nz,.in
            ld de,4
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ex de,hl
            ld a,h
            or l
            ret z
            jp talk
.in:        ld a,(P_FLAGS)
            bit PF_IN,a
            jr nz,.i
            ld a,(s_tide)
            ld (s_otide),a
.i:         ld a,(hl)
            ld (s_area),a
            inc hl
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld (s_x),de
            ld a,(hl)
            cp 2
            jr z,.t
            jr c,.s
            ld a,(s_otide)
.s:         ld (s_tide),a
.t:         ld a,1
            ld (s_go),a
            jp come
; IX = somebody or a chest before us, Z
facing:     ld ix,ent
            ld b,ENTS
.l:         ld a,(ix+0)
            dec a
            cp T_CRAB-1
            jr nc,.no
            ld a,(hx)
            sub (ix+1)
            call abs
            cp 15
            jr nc,.no
            ld a,(hy)
            sub (ix+2)
            call abs
            cp 13
            jr nc,.no
            xor a
            ret
.no:        ld de,ENTN
            add ix,de
            djnz .l
            or 1
            ret
board:      ld a,(s_flags)
            bit F_CONCH,a
            ld hl,t_nogo
            jp z,talk
            ld a,(s_tide)
            or a
            ld hl,t_aground
            jp z,talk
            call keep
            ld a,$AA
            call curtain
            xor a
            ld sp,STACK
            jp nextprog

; ---------------------------------------------------------------- everybody else
things:     ld a,(blow)            ; where the blade is
            cp 2
            ld a,(swing)
            jr nz,.one
            or a                    ; all round
            jr z,.nob
            jr .r
.one:       cp 6
            jr nc,.nob
            cp 2
            jr c,.nob
.r:            ld a,(way)
            add a,a
            ld e,a
            ld d,0
            ld hl,SWAT
            add hl,de
            ld a,(hx)
            add a,(hl)
            ld (bladex),a
            inc hl
            ld a,(hy)
            add a,(hl)
            jr .b
.nob:       ld a,255
.b:         ld (bladey),a
            ld hl,stillt
            ld a,(hl)
            or a
            jr z,.nos
            dec (hl)
.nos:       ld (still),a
            ld ix,ent
            ld b,ENTS
.l:         push bc
            ld a,(ix+0)
            cp T_BRAM
            jr z,.bram
            sub T_CRAB
            jr c,.no
            jr z,.crab
            dec a
            jr z,.gull
            dec a
            jr z,.heart
            dec a
            jr z,.pearl
            dec a
            jr nz,.no
            dec (ix+4)              ; a puff
            jr nz,.no
            call rnd                ; and what is left of it
            and 1
            add a,T_HEART
            ld (ix+0),a
            ld (ix+4),200
.no:        ld de,ENTN
            add ix,de
            pop bc
            djnz .l
            ld hl,(P_TICK)
            call jphl
            ld a,(s_hearts)
            or a
            ret nz
            ld hl,t_out             ; no hearts left
            call talk
            ld a,(s_most)
            ld (s_hearts),a
            ld a,2
            ld (s_go),a
            ld a,255                ; (the pack begins anew, too)
            ld (packof),a
            jp come
.bram:      call struck
            jr nz,.no
            ld a,F_LANTERN
            call flagat
            and (hl)
            call nz,beaten
            jr .no
.crab:      call crab
            jr .no
.gull:      call gull
            jr .no
.heart:     call reach
            jr nz,.old
            ld a,(s_most)
            ld b,a
            ld a,(s_hearts)
            cp b
            jr nc,.t
            inc a
            ld (s_hearts),a
            jr .t
.pearl:     call reach
            jr nz,.old
            ld a,(pearls)
            cp 99
            adc a,0
            ld (pearls),a
.t:         ld (ix+0),0
            ld a,FX_PEARL
            call sfx
            jr .no
.old:       ld a,(clock)
            rra
            jr c,.no
            dec (ix+4)
            jr nz,.no
            ld (ix+0),0
            jp .no
; are we at it?  Z = yes.  D, E = how far below and to the right of it we are
reach:      ld a,(hx)
            sub (ix+1)
            ld e,a
            call abs
            cp 9
            jr nc,.n
            ld a,(hy)
            sub (ix+2)
            ld d,a
            call abs
            cp 6
            jr nc,.n
            xor a
            ret
.n:         or 1
            ret
; does the blade hit it?  Z = yes
struck:     ld a,(bladey)
            cp 255
            jr z,.n
            ld a,(blow)
            cp 2
            jr nz,.one
            ld a,(hy)               ; all round: whatever is near
            sub 3
            sub (ix+2)
            call abs
            cp 17
            jr nc,.n
            ld a,(hx)
            sub (ix+1)
            call abs
            cp 24
            jr nc,.n
            xor a
            ret
.one:       ld a,(bladey)
            sub (ix+2)
            call abs
            cp 9
            jr nc,.n
            ld a,(bladex)
            sub (ix+1)
            call abs
            cp 14
            jr nc,.n
            xor a
            ret
.n:         or 1
            ret
; it touches us.  With the shield up (standing still, looking at it) it only slides off
touched:    ld a,(hurt)
            or a
            ret nz
            ld a,(s_flags)
            bit F_SWORD,a
            jr z,.ow
            ld a,(moving)
            ld b,a
            ld a,(swing)
            or b
            jr nz,.ow
            ld a,(hx)
            sub (ix+1)
            ld a,(way)
            jr c,.right             ; it is to our right
            cp 2
            jr z,.clank
            jr .vert
.right:     cp 3
            jr z,.clank
.vert:      ld a,(hy)
            sub (ix+2)
            ld a,(way)
            jr c,.below
            cp 1
            jr z,.clank
            jr .ow
.below:     or a
            jr nz,.ow
.clank:     ld (ix+4),30            ; it thinks again
            ld a,(ix+3)
            xor 1
            ld (ix+3),a
            ld a,10
            ld (hurt),a
            ld a,FX_CLANK
            jp sfx
.ow:        ld hl,s_hearts
            dec (hl)
            ld a,30
            ld (hurt),a
            ld a,FX_HURT
            call sfx
            ld e,8                  ; and back
            ld a,(hx)
            cp (ix+1)
            jr nc,.k
            ld e,-8
.k:         add a,e
            ld c,a
            ld a,(hy)
            ld b,a
            jp try
beaten:     call hitting
            ld (ix+0),T_PUFF
            ld (ix+4),10
            ld (ix+5),0
            ld a,FX_GONE
            jp sfx

; a blow lands at (IX): a spark there, and all stands still for two pictures
hitting:    ld a,2
            ld (hitstop),a
            ld a,3
            ld (sparkt),a
            ld a,(ix+1)
            ld (sparkx),a
            ld a,(ix+2)
            ld (sparkx+1),a
            ret

; a crab goes sideways, and comes at us when we are on its line.  The first blow turns it over, the second is the end of it
crab:       ld a,(ix+5)
            or a
            jr z,.up
            dec (ix+4)              ; on its back
            jr nz,.on
            ld (ix+5),0
            ld (ix+4),20
.on:        ld a,(ix+4)
            cp 74                   ; (the blow that did it is over)
            ret nc
            call struck
            ret nz
            jr beaten
.up:        call struck
            jr nz,.go
            ld (ix+5),1
            ld (ix+4),80
            ld a,FX_HIT
            call sfx
            call hitting
            ld a,(hx)               ; and it slides away from us
            cp (ix+1)
            ld a,6
            jr c,.k
            ld a,-6
.k:         add a,(ix+1)
            ld c,a
            ld b,(ix+2)
            call standable
            ret nz
            ld (ix+1),c
            ret
.go:        ld a,(still)
            or a
            ret nz
            call reach
            call z,touched
            ld a,(ix+4)
            or a
            jr z,.move
            dec (ix+4)
            ret
.move:      ld a,(hy)
            sub (ix+2)
            call abs
            cp 9
            jr nc,.stroll
            ld a,(hx)
            sub (ix+1)
            ld e,0
            jr nc,.r
            inc e
            neg
.r:         cp 52
            jr nc,.stroll
            ld (ix+3),e
            ld a,2
            call .side
            ld a,(clock)            ; and a little nearer to our line
            and 3
            ret nz
            ld a,(hy)
            cp (ix+2)
            ret z
            ld b,(ix+2)
            inc b
            jr nc,.v
            dec b
            dec b
.v:         ld c,(ix+1)
            call standable
            ret nz
            ld (ix+2),b
            ret
.stroll:    ld a,(clock)
            and 1
            ret nz
            call .side
            ld a,1
.side:      or a                    ; A steps on, its way
            jr nz,.n
            inc a
.n:         ld e,a
            bit 0,(ix+3)
            jr z,.p
            neg
.p:         add a,(ix+1)
            ld c,a
            ld b,(ix+2)
            call standable
            jr nz,.turn
            ld (ix+1),c
            ret
.turn:      ld a,(ix+3)
            xor 1
            ld (ix+3),a
            ld (ix+4),12
            ret

; a gull hangs about its place, and every so often comes down on us in a straight line
gull:       call struck
            jp z,beaten
            ld a,(still)
            or a
            ret nz
            ld a,(ix+5)
            or a
            jr z,.wait
            call reach
            call z,touched
            dec (ix+4)
            jr z,.home
            ld a,(ix+5)
            dec a
            jr nz,.back
            ld a,(ix+3)             ; down: to where we were, 3 dots at a time
            ld c,a
            ld b,(ix+8)
            ld e,3
            jr .fly
.back:      ld c,(ix+6)
            ld b,(ix+7)
            ld e,2
.fly:       ld a,c
            sub (ix+1)
            call .lim
            add a,(ix+1)
            ld (ix+1),a
            ld a,b
            sub (ix+2)
            call .lim
            add a,(ix+2)
            ld (ix+2),a
            ret
.lim:       jr c,.neg               ; A at most E, either way
            cp e
            ret c
            ld a,e
            ret
.neg:       neg
            cp e
            jr c,.nn
            ld a,e
.nn:        neg
            ret
.home:      ld a,(ix+5)
            dec a
            jr nz,.rest
            ld (ix+5),2
            ld (ix+4),45
            ret
.rest:      ld (ix+5),0
            call rnd
            and 63
            add a,30
            ld (ix+4),a
            ret
.wait:      ld a,(clock)            ; it circles
            add a,(ix+6)
            ld e,a
            ld d,0
            ld hl,COST
            add hl,de
            ld a,(hl)
            sra a
            sra a
            sra a
            add a,(ix+6)
            ld (ix+1),a
            dec (ix+4)
            ret nz
            ld (ix+4),20
            ld a,(hx)
            sub (ix+1)
            call abs
            cp 60
            ret nc
            ld a,(hy)
            sub (ix+2)
            call abs
            cp 40
            ret nc
            ld a,(hx)
            ld (ix+3),a
            ld a,(hy)
            ld (ix+8),a
            ld (ix+4),26
            ld (ix+5),1
            ld a,FX_CRY
            jp sfx

; ================================================================ sound
; What plays here, by day and by night (then only once the lamp is lit): 0 nothing.  Then there is only what one hears there
pickmusic:  ld hl,P_DAY
            ld a,(s_night)
            or a
            jr z,.set
            ld a,(P_FLAGS)
            bit PF_NIGHTS,a
            jr z,.set
            ld hl,P_NIGHT
            ld a,(s_flags)
            bit F_LIT,a
            ld a,0
            jr z,.have
.set:       ld a,(hl)
.have:      ld (tune),a
            or a
            jr nz,settune
            ld a,TU_CALLOW          ; (the player itself is always needed)
settune:    ld e,a
            ld d,0
            ld hl,TUNEU*4
            add hl,de
            jp tunein
sounds:     xor a
            ld (blp),a
            ld a,(muson)
            or a
            jr z,.air
            ld a,(tune)
            or a
            jr z,.air
            call TUNESEQ
            ld a,(fxp+1)
            or a
            ret z
            xor a
            ld (blp),a
            ret
.air:       ld hl,airt
            dec (hl)
            ret nz
            call rnd
            and 63
            add a,55
            ld (hl),a
            ld a,(fxp+1)
            or a
            ret nz
            ld a,(P_FLAGS)
            bit PF_IN,a
            ld a,FX_DRIP
            jp nz,sfx
            call rnd
            and 3
            ld b,a
            ld a,(s_night)
            or b
            ld a,FX_CRY
            jp z,sfx
            ld a,FX_WAVE
            jp sfx

; ================================================================ the panel
message:    ld (msgp),hl
            ld (msgt),bc
            ret
hud:        ld a,(clock)            ; every second picture: the letters found take two to put up (panel)
            rra
            ret c
            ld hl,(msgt)
            ld a,h
            or l
            jr z,.usual
            dec hl
            ld a,h
            or l
            jr z,.last
            dec hl
.last:      ld (msgt),hl
            ld hl,(msgp)
            ld de,panwant
            ld bc,32
            ldir
            jp panfind
.usual:     ld hl,panwant
            ld (hl),G_SPACE
            inc hl
            ld a,(s_hearts)
            ld c,a
            ld a,(s_most)
            ld d,a
            ld b,MOSTH
.h:         ld a,c
            or a
            jr z,.no
            dec c
            ld a,G_HEART
            jr .e
.no:        ld a,d
            or a
            ld a,G_SPACE
            jr z,.e
            ld a,G_NOHEART
.e:         ld (hl),a
            ld a,d
            or a
            jr z,.z
            dec d
.z:
            inc hl
            djnz .h
            ld (hl),G_SPACE
            inc hl
            ld (hl),G_PEARL
            inc hl
            ld a,(pearls)
            call two
            ld (hl),c
            inc hl
            ld (hl),b
            inc hl
            ld (hl),G_SPACE
            inc hl
            ex de,hl
            ld a,(zone)             ; what SPACE does here, or where we are
            ld hl,PROMPTS
            cp Z_BOAT
            jr z,.c
            ld hl,PROMPTS+PLACEN
            cp Z_FISH
            jr z,.c
            sub Z_SPOT
            jr c,.where
            cp 10
            jr nc,.where
            ld hl,(P_PROMPT)
            jr .at
.where:     push de                 ; a post we could reach from here, in sight or not
            call posted_
            pop de
            ld hl,PROMPTS+2*PLACEN
            jr z,.c
            ld a,(s_tide)
            ld hl,P_NAMES
.at:        ld bc,PLACEN
            or a
            jr z,.c
.a:         add hl,bc
            dec a
            jr nz,.a
.c:         ld bc,PLACEN
            ldir
            jp panfind

; ---------------------------------------------------------------- talk: three lines of 30 letters over the picture, which stands still
; HL = the words: letters, 254 a new line, 253 a new page, 255 the end
; HL is where the words are among all words on the card; each lies within one sector
talk:       push hl
            ld l,h
            ld h,0
            srl l
            ld de,TEXTU*4
            add hl,de
            ld de,TEXTS
            ld bc,1*256+3
            call sectors
            pop hl
            ld a,h
            and 1
            add a,HIGH(TEXTS)
            ld h,a
            ld (tkp),hl
            ld a,1
            ld (tkon),a             ; (the tests want to know)
            xor a
            ld (moving),a
            ld (swing),a
.page:      xor a
            ld (tkn),a
.l:         call controls
            ld a,(pressed)
            and 16
            jr z,.no
            ld a,(tkfull)
            or a
            jr nz,.next
            ld a,200
            ld (tkn),a
.no:        ld hl,tkn
            ld a,(hl)
            add a,2
            jr nc,.k
            ld a,254
.k:         ld (hl),a
            call hud
            call compose
            call heldup
            call box
            ld a,(tkfull)           ; a murmur while the letters come
            or a
            jr nz,.q
            ld a,(clock)
            and 3
            jr nz,.q
            ld a,(fxp+1)
            or a
            ld a,FX_TALK
            call z,sfx
.q:         call present
            ld hl,clock
            inc (hl)
            jr .l
.next:      ld hl,(tkend)
            ld a,(hl)
            inc hl
            ld (tkp),hl
            cp 253
            jr z,.page
            xor a
            ld (pressed),a
            ld (tkon),a
            ret
; the box, and the first (tkn) letters in it
box:        ld hl,BUF+34*32
            ld b,32
.t:         ld (hl),$55
            inc hl
            djnz .t
            ld de,BUF+35*32+1
            ld bc,21*32-1
            ld (hl),$AA
            ldir
            call pollkeep
            ld hl,(tkp)
            ld de,BUF+37*32+1
            ld a,(tkn)
            ld c,a
            xor a
            ld (tkfull),a
.l:         ld a,(hl)
            cp 253
            jr nc,.cmd
            dec c
            ret z
            inc hl
            cp G_SPACE
            jr z,.sp
            push hl
            push bc
            call glyph
            pop bc
            pop hl
            ld a,c
            and 7
            jr nz,.l
            call pollkeep
            jr .l
.sp:        inc de
            jr .l
.cmd:       cp 254
            jr nz,.end
            inc hl
            ld a,e                  ; the next line, 6 rows on
            and $E0
            add a,LOW(6*32+1)
            ld e,a
            ld a,d
            adc a,0
            ld d,a
            jr .l
.end:       ld (tkend),hl
            ld a,1
            ld (tkfull),a
            ld a,(clock)            ; more?  Something winks in the corner
            and 8
            ret z
            ld a,$5A
            ld (BUF+53*32+30),a
            ld (BUF+54*32+30),a
            ret

; The game into the book, or out of it: the one who can is fetched for it, to the bottom of the picture being made (save.asm)
sv_save:    call svload
            jp SAVEAT
sv_peek:    call svload
            jp SAVEAT+3
svload:     ld hl,SAVEPU*4
            ld de,SAVEAT
            ld bc,1*256+3
            jp sectors
RINGS       equ 1
pl_ring:    push hl
            ld hl,(P_NOTE)
            ex (sp),hl
            ret
; LDIR with the second bank in.  From here, not from a pack: on a VZ200 that bank begins at $9000, and the pack is gone meanwhile
ldir7:      ld a,7
            out ($37),a
            ldir
            ld a,3
            out ($37),a
            ret
waves:      db 0                    ; the conch is heard: the ring that comes next
            include "play.asm"
; ---------------------------------------------------------------- what changes
hx:         db 0
hy:         db 0
way:        db 0
steps:      db 0
moving:     db 0
swing:      db 0
blow:       db 0
again:      db 0
charge:     db 0
hitstop:    db 0
blade:      db 0
bpose:      db 0
arc:        db 0
oldway:     db 0
sparkt:     db 0
sparkx:     dw 0
hurt:       db 0
pose:       db 0
holdup:     db 0
washed:     db 0
zone:       db 0
bladex:     db 0
bladey:     db 0
doney:      db 0
camx:       db 0
camy:       db 0
held:       db $FF
fly:        db 0
flyx:       db 0
flyy:       db 0
flyat:      dw 0
hooked:     db 0
hookx:      dw 0
still:      db 0
stillt:     db 0
heavy:      db 0
holdp:      dw 0
rulep:      dw 0
packof:     db 255
keepent:    db 0
pressed:    db 0
tune:       db 0
airt:       db 40
msgp:       dw 0
msgt:       dw 0
tkp:        dw 0
tkend:      dw 0
tkn:        db 0
tkfull:     db 0
tkon:       db 0
ent:        ds ENTN*ENTS
engineend:
            assert $ <= $6000

            org $8E04
LDATA:
            dw IDENT
            include "../build/ldata.inc"
dataend:
            assert $ <= PACK
