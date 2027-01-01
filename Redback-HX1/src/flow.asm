; ================================================================ the campaign: worlds, missions, films, the map one chooses from, and what is saved
; A mission is one unit at MH (build.py, mission_unit)
MH          equ $B000
MH_BASE     equ MH+0                ; the world: its first 4K block on the card
MH_TALL     equ MH+2                ; 0: 1,024 rows, 1: 2,048 rows and narrow
MH_WORLD    equ MH+3
MH_CAMX     equ MH+4                ; how far the view goes
MH_CAMY     equ MH+6
MH_PX       equ MH+8                ; and we
MH_PY       equ MH+10
MH_HX       equ MH+12               ; where one lands
MH_HY       equ MH+14
MH_SX       equ MH+16               ; where one starts, heading, height
MH_SY       equ MH+18
MH_SH       equ MH+20
MH_SA       equ MH+21
MH_NT       equ MH+22               ; the first NT things are targets, those up to NG people to fetch
MH_NG       equ MH+23
MH_STAGE    equ MH+24               ; 1: a flying stage: always forward, walls, and it ends at the top
MH_NWAY     equ MH+25
MH_HGT      equ MH+26               ; the heights' unit
MH_MSG      equ MH+28               ; two plates of its own: what to do, and now go home
MH_ENT      equ MH+64
MH_WAYS     equ MH_ENT+768
HGT         equ $EC00               ; heights, in the helicopter's bank: a block of 32 x 32 dots -> one of 256 tiles of 4 x 4 heights

load_mission:                       ; A = number
            ld l,a
            ld h,0
            ld de,MISSU
            add hl,de
            xor a
            ld de,MH
            ld b,1
            call r_load
            jp c,dead
            ld a,(MH_WORLD)
            ld hl,worldis
            cp (hl)
            ret z
            ld (hl),a
            ld hl,(MH_HGT)
            ld de,HGT
            ld b,2
            call to_bank7
            jp gen_blit
; B units from HL on to DE in the other upper bank, by way of the picture copier (below $9000: on a VZ200 the bank begins there)
to_bank7:   push bc
            push hl
            push de
            xor a
            ld de,GENBLIT
            ld b,1
            call r_load
            jp c,dead
            pop de
            ld a,7
            out ($37),a
            ld hl,GENBLIT
            ld bc,2048
            ldir
            ld a,3
            out ($37),a
            pop hl
            inc hl
            pop bc
            djnz to_bank7
            ret

; how high the ground is under us -> A and (gh), rows
getgh:      ld hl,(px)
            ld de,(py)
            call gh_at
            ld (gh),a
            ret
gh_at:      ld a,d                  ; y / 32
            add a,a
            add a,a
            add a,a
            ld b,a
            ld a,e
            rlca
            rlca
            rlca
            and 7
            or b
            push hl
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(MH_TALL)
            or a
            jr nz,.s
            add hl,hl
            add hl,hl
.s:         ex (sp),hl
            ld a,h                  ; x / 32
            add a,a
            add a,a
            add a,a
            ld b,a
            ld a,l
            rlca
            rlca
            rlca
            and 7
            or b
            ld c,a
            ld a,l                  ; which of the tile's 16
            rrca
            rrca
            rrca
            and 3
            ld l,a
            ld a,e
            rrca
            and 12
            or l
            ld e,a
            pop hl
            ld b,HIGH(HGT)
            add hl,bc
            ld a,7
            out ($37),a
            ld l,(hl)
            ld h,0
            add hl,hl
            add hl,hl
            add hl,hl
            ld bc,HGT+2048
            add hl,bc
            ld a,e
            srl a
            or l
            ld l,a
            ld d,(hl)
            ld a,3
            out ($37),a
            ld a,d
            bit 0,e
            jr nz,.lo
            rrca
            rrca
            rrca
            rrca
.lo:        and 15
            ld e,a
            ld d,0
            ld hl,hlev
            add hl,de
            ld a,(hl)
            ret

; ================================================================ films: one unit a picture, 64 rows; row 56 is not shown but says how long, what sound, and flags
; (1 new words below, 2 wait for fire).  A = number, 0 none.  C = fire was pressed
film:       or a
            ret z
            ld l,a
            ld h,0
            add hl,hl
            add hl,hl
            ld de,FILMT-4
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            inc hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld (f_unit),de
            ld (f_left),bc
            call blank
.next:      ld hl,(f_unit)
            call still
            jr c,.skip
            ld a,(f_ctl+1)
            or a
            call nz,sfx
.show:      call f_show
            ld a,(pressed)
            and 48
            jr nz,.skip
            ld a,(f_ctl+2)
            bit 1,a
            jr nz,.show
            ld hl,f_ctl
            dec (hl)
            jr nz,.show
            ld hl,(f_unit)
            inc hl
            ld (f_unit),hl
            ld hl,(f_left)
            dec hl
            ld (f_left),hl
            ld a,h
            or l
            jr nz,.next
            ret
.skip:      scf
            ret
still:      xor a                   ; picture HL -> BUF
            call read_unit
            ret c
            ld hl,BUF
            ld (buftop),hl
            ld hl,BUF+56*32
            ld de,f_ctl
            ld bc,4
            ldir
            ld a,(f_ctl+2)          ; new words: kept aside, for they take four pictures to put up
            rra
            ret nc
            ld hl,BUF+57*32
            ld de,SHBUF
            ld bc,7*32
            ldir
            xor a
            ld (f_part),a
            ret
f_show:     call pollfs
            call present
            ld a,(f_part)           ; two rows of the words in each blanking, no more
            cp 4
            jr nc,.no
            inc a
            ld (f_part),a
            ld bc,64
            cp 4
            jr nz,.w
            ld c,32
.w:         dec a
            rrca
            rrca
            ld l,a                  ; x 64
            ld h,0
            push hl
            ld de,VRAM+57*32
            add hl,de
            ex de,hl
            pop hl
            ld h,HIGH(SHBUF)
            ldir
.no:        jp controls

; ================================================================ a film with music, A = 0 the opening, 1 the story, 2 a flight is done.  C = fire was pressed
; The player (reel.asm) and its kernel go where the picture copier, the tables and the drawings are, so those are loaded again afterwards
reel:       ld e,a
            ld a,(rmode)            ; they need the fastest way to read.  Without it: a still title, no story
            or a
            jr z,.fast
            ld a,e
            or a
            ret nz
            ld a,F_TITLE
            jp film
.fast:
            ld a,(outp)             ; for the cassette socket alone they are there a second time
            dec a
            ld a,e
            jr nz,.spk
            add a,NCLIP
.spk:       add a,a
            ld e,a
            ld d,0
            ld hl,CLIPT
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld (clipsec),de
            call quiet
            call snd_reset
            call blank
            ld (filmsp),sp
            ld hl,PLAYU
            ld bc,PLAYLEN
            ld de,PLAYSUM
            call code
            xor a
            ld hl,KERNU
            ld de,KERN_ORG
            ld b,KERNN
            call r_load             ; (the player looks whether that is right)
            jp nc,$8000
            jp dead
; The unit HL to $8000, and is it right?  BC = how long, DE = what it adds up to
code:       ld a,6
.try:       push af
            push bc
            push de
            push hl
            xor a
            ld de,$8000
            ld b,1
            call r_load
            pop hl
            pop de
            pop bc
            push bc
            push de
            push hl
            jr c,.bad
            ld hl,$8000
            ld de,0
.sum:       ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.sum
            pop bc
            pop hl
            push hl
            push bc
            or a
            sbc hl,de
            jr z,.ok
.bad:       pop hl
            pop de
            pop bc
            pop af
            dec a
            jr nz,.try
            jp dead
.ok:        pop hl
            pop de
            pop bc
            pop af
            ret
; The pages (pages.asm), A = which.  They go where the picture copier is
ovl:        push af
            call quiet
            ld hl,OVLU
            ld bc,OVLLEN
            ld de,OVLSUM
            call code
            pop af
            call $8000
            push af
            call gen_blit
            pop af
            ret
film_done:  ld sp,(filmsp)
            push af
            ld hl,EXTS              ; the player's variables were on top of it
            ld (r_last),hl
            call blank
            call load_up
            call gen_blit
            call gen_read
            xor a
            ld (pend),a
            ld a,$FF                ; whoever still holds fire has not pressed it again
            ld (held),a
            pop af
            or a
            ret z
            scf
            ret
load_up:    xor a
            ld hl,TABU
            ld de,DATA
            ld b,TABN
            call r_load
            jp c,dead
            xor a
            ld hl,SPRU
            ld de,SPRITES
            ld b,SPRN
            call r_load
            jp c,dead
            xor a
            ld hl,CRASHU
            ld de,CRASH
            ld b,1
            call r_load
            ret nc
            jp dead

; ================================================================ where one chooses: a picture for each (reached, chosen)
title:      ld sp,STACK
            call joytest
            xor a                   ; the opening
            call reel
            jr c,menu
            ld a,M_DEMO
            call load_mission
            call frame_page
            jp new_demo
menu:       ld sp,STACK
            call blank
            ld a,(reached)
            ld (step),a
.draw:      ld a,(reached)          ; x NSTEP + chosen
            ld b,a
            ld a,(step)
            ld e,a
            ld d,0
            ld hl,MENUU
            add hl,de
            ld e,NSTEP
            inc b
            jr .m1
.m0:        add hl,de
.m1:        djnz .m0
            call still
            ld a,(level)            ; how hard, and how to change that, beside the name
            ld e,a
            add a,a
            add a,a
            add a,a
            sub e
            ld e,a
            ld d,0
            ld hl,s_lvls
            add hl,de
            ld de,SHBUF+32+1
            call print
            ld hl,s_setup
            ld de,SHBUF+32+24
            call print
.l:         call f_show
            call X_MENU             ; the options, the map of that flight
            jr c,.draw
            ld a,(pressed)
            ld hl,step
            bit 4,a
            jr nz,play
            ld b,(hl)
            and 9                   ; up or right: on
            jr nz,.on
            ld a,(pressed)
            and 6
            jr z,.l
            ld a,b
            or a
            jr z,.l
            dec (hl)
            jr .moved
.on:        ld a,(reached)
            cp b
            jr z,.l
            inc (hl)
.moved:     ld a,S_GUN
            call sfx
            jr .draw
play:       ld sp,STACK
            ld a,(step)             ; how it began, before the first flight
            or a
            jr nz,.b
            ld a,1
            call reel
            ld a,4                  ; and how to play
            call ovl
.b:         call seq
            inc hl
            ld a,(hl)               ; the briefing
            call film
            call seq
            ld a,(hl)
            call load_mission
            ld a,3
            ld (lives),a
            call frame_page
            jp new_game
done:       ld sp,STACK             ; the mission is flown
            ld a,2
            call reel
            call seq
            inc hl
            inc hl
            ld a,(hl)               ; over 127: one with music
            add a,a
            jr nc,.short
            rrca
            call reel
            jr .seen
.short:     ld a,(hl)
            call film
.seen:      ld hl,step
            ld a,(hl)
            inc a
            cp NSTEP
            jp nc,title
            ld (hl),a
            ld hl,reached
            cp (hl)
            jr c,play
            jr z,play
            ld (hl),a
            ld a,1
            call ovl
            jp play
seq:        ld a,(step)             ; -> HL: mission, film before, film after
            ld e,a
            add a,a
            add a,e
            ld e,a
            ld d,0
            ld hl,SEQ
            add hl,de
            ret

hlev:       db 0,2,4,6,8,10,13,16,20,25,30,36,43,50,58,66
worldis:    db 255
reached:    db 0
step:       db 0
lives:      db 3
f_unit:     dw 0
f_left:     dw 0
f_ctl:      db 0,0,0,0
f_part:     db 4
clipsec:    dw 0
filmsp:     dw 0
