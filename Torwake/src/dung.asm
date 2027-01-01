; =====================================================================
;  Inside the giant: what its five places have in common (tools/dungeon.py has the maps, ov_ear.asm and so on what is peculiar to each).
;  A thing is 8 bytes: what   x (2)   y   its flag, 255 none   a value   its shape or half its width   half its height
; =====================================================================
DENTS       equ OVL+52              ; those who live there, 18 at most
DHEAD       equ OVL+27
dh_things   equ DHEAD
dh_n        equ DHEAD+2
dh_x        equ DHEAD+3
dh_y        equ DHEAD+5
dh_bx0      equ DHEAD+6
dh_bx1      equ DHEAD+8
dh_bx       equ DHEAD+10
dh_by       equ DHEAD+12
dh_bhp      equ DHEAD+13
dh_css      equ DHEAD+14
dh_name     equ DHEAD+15
dh_signs    equ DHEAD+17
dh_chime    equ DHEAD+19
dh_drum     equ DHEAD+21
BOSSF       equ 31
; ---------------------------------------------------------------- there and back.  Asked for with (goto), done between two pictures: 1 to 5 in, 255 out, 128 on a film
travel:     ld hl,goto
            ld b,(hl)
            ld (hl),0
            ld a,b
            cp 200
            jp z,go_ending
            cp 100
            jp z,bird
            inc a
            jr z,.leave
            sub 129                 ; 128 and more: a film (that is all; we stay where we are)
            jr nc,cut
            ld a,b
            ld (restin),a
            ld hl,(hx)
            ld de,(hy)
            ld a,(inside)           ; (from the cave of the ear: we wake at its mouth)
            or a
            jr z,.land
            ld hl,EARX
            ld de,EARY
.land:      ld (restx),hl
            ld (resty),de
            ld a,(age)
            ld (restage),a
            ld a,(hlife)
            push af
            ld a,b
            call dung_in
            pop af
            ld (hlife),a
            call panel_make
            call sv_save            ; (if the card will not have it, the lookouts say so)
            ld a,F_DEEP
            ld (fan),a
            jp redraw
.leave:     ld hl,newpart           ; with a new part of the lullaby: its film first, then here again
            ld a,(hl)
            or a
            jr z,cut.out
            bit 7,(hl)
            jr nz,cut.out
            set 7,(hl)
            ld hl,goto
            ld (hl),255
            add a,FILM_EAR-1
; Film A in the middle of the game.  The title's overlay puts the game by, and brings it back (cutscene, back_in).  No music, no films
cut:        ld (fclip),a
            ld a,(muson)
            or a
            ret z
            xor a
            call ov_load
            jp OVL+6
.out:       xor a
            ld (restin),a
            call wake
            ld a,12
            call sfx
            call sv_save
            ld hl,newpart
            ld a,(hl)
            or a
            jp z,redraw
            ld (hl),0
            add a,a                 ; what it says to us (bit 7 goes)
            ld e,a
            ld d,0
            ld hl,P_PARTS-2
            add hl,de
            jp found.say
; Into place A, or awake again at its door
dung_in:    ld (dung),a
            inc a
            call ov_load
            call drop
            ld a,1
            ld (inside),a
            ld a,(dh_css)
            ld (css),a
            ld a,(dung)
            dec a
            ld c,a
            add a,a
            add a,a
            ld e,a
            ld d,0
            ld hl,dbits
            add hl,de
            ld (dfl),hl
            ld a,c
            add a,NROOMS
            ld (roomn),a
            ld hl,dv0
            ld de,dv0+1
            ld bc,dv1-dv0-1
            ld (hl),0
            ldir
            ld hl,(dh_x)
            ld (hx),hl
            ld a,(dh_y)
            ld l,a
            ld h,0
            ld (hy),hl
            ld a,1
            ld (hdir),a
            jp woken

; ---------------------------------------------------------------- flags
; Flag A -> (HL), A = its bit.  Uses C
f_addr:     ld c,a
            rrca
            rrca
            rrca
            and 3
            ld hl,(dfl)
            add a,l
            ld l,a
            jr nc,.k
            inc h
.k:         ld a,c
            and 7
            push hl
            ld hl,bits
            add a,l
            ld l,a
            jr nc,.j
            inc h
.j:         ld a,(hl)
            pop hl
            ret
f_test:     cp 255                  ; NZ = it is set
            jr nz,.t
            xor a
            ret
.t:         call f_addr
            and (hl)
            ret
f_set:      call f_addr
            or (hl)
            ld (hl),a
            ret
f_clr:      call f_addr
            cpl
            and (hl)
            ld (hl),a
            ret

mykeys:     ld a,(dung)
            dec a
            ld e,a
            ld d,0
            ld hl,dkeys
            add hl,de
            ret
; ---------------------------------------------------------------- the one who waits at the end
; C = the fight is on
b_on:       ld a,BOSSF
            call f_test
            jr nz,.off
            ld a,(hy)
            cp 82
            jr nc,.off
            ld hl,(hx)
            ld de,(dh_bx0)
            or a
            sbc hl,de
            jr c,.off
            ld hl,(hx)
            ld de,(dh_bx1)
            or a
            sbc hl,de
            jr nc,.off
            ld a,(bon)
            or a
            scf
            ret nz
            inc a
            ld (bon),a
            call lie_down           ; nobody else comes in on it
            ld hl,(dh_bx)
            ld (bossx),hl
            ld a,(dh_by)
            ld l,a
            ld h,0
            ld (bossy),hl
            ld a,(dh_bhp)
            ld (bhp),a
            xor a
            ld (bst),a
            ld a,40
            ld (bct),a
            ld a,F_BOSS
            ld (fan),a
            ld a,7
            call sfx
            scf
            ret
.off:       ld a,(bon)
            or a
            ret z
            xor a
            ld (bon),a
            or a
            ret
; two dots and a row nearer to (btx), (bty).  Z = there
b_step:     ld c,0
            ld hl,(bossx)
            ld de,(btx)
            push hl
            call apart
            pop hl
            cp 3
            jr c,.y
            inc c
            ld de,2
            ld a,(sidebit)
            or a
            jr nz,.r
            ld de,-2
.r:         add hl,de
            ld (bossx),hl
.y:         ld hl,(bossy)
            ld de,(bty)
            push hl
            call apart
            pop hl
            or a
            jr z,.e
            inc c
            inc hl
            ld a,(sidebit)
            or a
            jr nz,.d
            dec hl
            dec hl
.d:         ld (bossy),hl
.e:         ld a,c
            or a
            ret
b_aim:      ld hl,(hx)
            ld (btx),hl
            ld hl,(hy)
            ld (bty),hl
            ret
; We come too close (B dots, C rows): that hurts
b_touch:    ld hl,(bossx)
            ld de,(bossy)
            call hnear
            ret nc
            ld a,(hdir)
            xor 1
            jp hurt
; C = the spade has come down on it
b_struck:   ld hl,(bossx)
            ld de,(bossy)
            ld bc,20*256+14
            jp bnear
; One blow.  The last one ends it
b_hurt:     ld hl,(bossx)
            ld de,(bossy)
            call struck
            ld a,8
            ld (bfl),a
            ld a,3
            call sfx
            ld hl,bhp
            dec (hl)
            jr z,.end
            ld a,(edge)
            or a
            ret z
            dec (hl)
            ret nz
.end:       ld a,BOSSF
            call f_set
            ld a,20
            ld (shake),a
            ld a,8
            ld (flash),a
            ld a,F_WON
            ld (fan),a
            ld a,7
            jp sfx
; Drawing HL there, unless it flickers
b_draw:     push hl
            ld hl,bfl
            call count
            pop hl
            ld a,(bfl)
            and 1
            ret nz
            ld bc,(bossx)
            ld de,(bossy)
            jp draw

