; =====================================================================
;  missions.asm - contracts: work offered at every station, and the hunt
;  for the Black Fleet.  The words are in bank 0 (data/missions.inc).
;
;  A contract: its kind, the system, units (freight) or stage (the
;  fleet), jumps left, the pay in tenths.
; =====================================================================
C_KIND          equ 0
C_SYS           equ 1
C_QTY           equ 2
C_JUMPS         equ 3
C_PAY           equ 4
C_SIZE          equ 6
K_COURIER       equ 1
K_FREIGHT       equ 2
K_HUNT          equ 3
K_FLEET         equ 4
FLEET_KILLS     equ 20                  ; offered from Veteran on,
FLEET_DONE      equ 5                   ; to pilots with this much work done
FLEET_OVER      equ 254                 ; (fleet) beaten: tell the story next
FLEET_TOLD      equ 255                 ; time we dock

; ---------------------------------------------------------------------
; three offers for this station, and the fleet's if we have earned it
; ---------------------------------------------------------------------
gen_offers:
        ld ix,offers
        ld a,(max_fuel)                 ; a package, one jump away
        ld c,a
        ld de,K_COURIER*256+3
        ld hl,400
        call .make
        ld a,(max_fuel)                 ; freight, twice as far
        add a,a
        jr nc,$+4
        ld a,255
        ld c,a
        ld de,K_FREIGHT*256+6
        ld hl,500
        call .make
        ld b,10                         ; 5..14 units, 4 credits each
        call rand_below
        add a,5
        ld (ix+C_QTY-C_SIZE),a
        ld b,a
.units: ld l,(ix+C_PAY-C_SIZE)
        ld h,(ix+C_PAY+1-C_SIZE)
        ld de,40
        add hl,de
        ld (ix+C_PAY-C_SIZE),l
        ld (ix+C_PAY+1-C_SIZE),h
        djnz .units
        ld a,(max_fuel)                 ; a pirate with a price on its head
        ld c,a
        ld de,K_HUNT*256+0
        ld hl,1500
        call .make
        ld (ix+C_KIND),0
        ld a,(fleet)
        or a
        ret nz
        ld a,(kills)
        cp FLEET_KILLS
        ret c
        ld a,(jobs)
        cp FLEET_DONE
        ret c
        ld a,(max_fuel)
        ld c,a
        ld de,K_FLEET*256+0
        ld hl,50000
        call .make
        ld (ix+C_QTY-C_SIZE),1
        ret
; D = kind, E = jumps, HL = basic pay, C = how far at most (tenths)
.make:  ld (ix+C_KIND),d
        ld (ix+C_JUMPS),e
        ld (ix+C_QTY),0
        push hl
        call pick_sys
        ld (ix+C_SYS),a
        add hl,hl                       ; and 0.4 credits a tenth of a ly
        add hl,hl
        pop de
        add hl,de
        ld (ix+C_PAY),l
        ld (ix+C_PAY+1),h
        ld de,C_SIZE
        add ix,de
        ret

; A = some system 2 ly to C tenths away, HL = its distance
pick_sys:
        ld b,0
.t:     push bc
        call rand
        ld b,a
        ld a,(cur_sys)
        cp b
        jr z,.n
        push bc
        call sys_dist
        pop bc
        ld a,h
        or a
        jr nz,.n
        ld a,l
        cp 20
        jr c,.n
        pop de                          ; E = the limit
        push de
        ld a,e
        cp l
        jr c,.n
        pop de
        ld a,b
        ret
.n:     pop bc
        djnz .t
        ld c,255                        ; (nothing so near: farther, then)
        jr .t

; ---------------------------------------------------------------------
; hooks: a jump, a sortie's start, a kill, docking
; ---------------------------------------------------------------------
job_jump:                               ; a jump nearer the deadline
        ld a,(contract)
        dec a
        cp K_FREIGHT
        ret nc                          ; (a hunt has no deadline)
        ld hl,contract+C_JUMPS
        ld a,(hl)
        or a
        jr z,.late
        dec (hl)
        ret nz
        ld a,(contract+C_SYS)
        ld hl,cur_sys
        cp (hl)
        ret z                           ; just in time: dock, and it counts
.late:  xor a
        ld (contract),a
        inc a
        ld (job_lost),a
        ret

job_flight:                             ; in space: what about our work here?
        ld hl,job_lost
        ld a,(hl)
        ld (hl),0
        or a
        ld a,MT_LATE
        jp nz,job_say
        ld a,(contract)
        or a
        ret z
        ld hl,(contract+C_SYS)
        ld a,(cur_sys)
        cp l
        ret nz
        ld a,(contract)
        cp K_HUNT
        ld a,MT_HERE
        jp c,job_say
        ld a,(contract+C_QTY)           ; the fleet's last stand: an escort
        cp 3
        call z,do_ambush
        call find_free
        ret nc
        push iy
        pop ix
        xor a
        ld (ix+O_TMR),a
        ld (ix+O_EV),a
        ld (ix+O_TYPE),T_RAPTOR
        ld (ix+O_FLAG),4                ; (the one we are after)
        ld (ix+O_SPD),12
        ld (ix+O_CD),60
        ld (ix+O_AIM),2
        ld a,(contract+C_QTY)           ; 9 hits, and 2 a stage
        add a,a
        add a,9
        ld (ix+O_HP),a
        call ori_toward
        ld (ix+O_X),low 500
        ld (ix+O_X+1),high 500
        ld (ix+O_Y),150
        ld (ix+O_Y+1),0
        ld (ix+O_Z),low 2900
        ld (ix+O_Z+1),high 2900
        ld hl,SFX_ALARM
        ld a,6
        call sfx
        ld a,MT_MARK                    ; "MARK AHEAD: " and a name
        call job_text
        ld de,msgbuf
        call strcpy
        ld a,(contract+C_SYS)
        and 7
        ld hl,MARKS
        call nth_str
        call strcpy
        ld hl,msgbuf
        jp message

; IX, destroyed by us, was the one
job_kill:
        ld hl,contract+C_KIND
        ld a,(hl)
        cp K_HUNT
        ret c
        jr z,.paid
        ld a,(contract+C_QTY)
        cp 3
        jr z,.over
        inc a                           ; the trail leads on
        ld (contract+C_QTY),a
        ld a,(max_fuel)
        ld c,a
        push ix
        call pick_sys
        pop ix
        ld (contract+C_SYS),a
        ld (target_sys),a
        ld a,MT_TRAIL
        jr job_say
.over:  ld a,FLEET_OVER
        ld (fleet),a
.paid:  call job_pay
        ld a,MT_PAID
; A = text number: to the message line
job_say:
        call job_text
        jp message
job_text:
        ld hl,MISSION_TEXT
        jp nth_str

; the work is done: pay for it
job_pay:
        ld de,(contract+C_PAY)
        call cr_add
        ld hl,jobs
        inc (hl)
        jr nz,$+3
        dec (hl)
        xor a
        ld (contract),a
        ret

; docked: was it here?  And the end of the story
job_dock:
        ld a,(fleet)
        cp FLEET_OVER
        jr z,.story
        ld a,(contract)
        or a
        ret z
        cp K_HUNT
        ret nc
        ld hl,(contract+C_SYS)
        ld a,(cur_sys)
        cp l
        ret nz
        ld hl,(contract+C_PAY)
        push hl
        call job_pay
        ld a,SG_GREEN
        ld b,MT_DONE
        call job_page
        pop hl
        ld de,MENU_CELLS+8*40+11
        ld c,WHITE<<4
        call print_cr10
        jr .stats
.story: ld a,FLEET_TOLD
        ld (fleet),a
        ld a,SG_YELLOW
        ld b,MT_STORY
        call job_page
        ld hl,WIN_ART
        ld de,MENU_CELLS+2*40
        ld bc,4*256+32
        call raw_block
.stats: ld a,MT_JOBS
        ld bc,8*256+13
        call job_line
        ld a,(jobs)
        call print_dec3
        call wait_release
.k:     call wait_field
        call anykey
        jr z,.k
        jp wait_release

; a page in colour A: text B the title, the next three on rows 7, 8, 10
job_page:
        push bc
        push af
        ld a,b
        call job_text
        ld de,txt_anykey
        pop af
        call ui_frame
        pop bc
        inc b
        ld a,b
        push bc
        ld bc,2*256+7
        call job_line
        pop bc
        inc b
        ld a,b
        push bc
        ld bc,2*256+8
        call job_line
        pop bc
        inc b
        ld a,b
        ld bc,2*256+10
; text A at (B, C)
job_line:
        push bc
        call job_text
        pop bc
        jp ui_label

; ---------------------------------------------------------------------
; C when docked: the board, or the work in hand
; ---------------------------------------------------------------------
jobs_screen:
        xor a
        ld (mkt_sel),a
.again: ld hl,txt_jgive
        ld a,(contract)
        or a
        jr nz,$+5
        ld hl,txt_jhelp
        push hl
        ld hl,txt_jobs
        ld a,(cur_sys)
        call ui_title2
        pop de
        ld a,SG_BLUE
        call ui_frame
        ld c,10
        call ui_stripe
        ld a,(contract)
        or a
        jp nz,.hand
.draw:  ld ix,offers
        ld b,0
.row:   ld a,(ix+C_KIND)
        or a
        jr z,.shown
        ld a,(mkt_sel)
        cp b
        ld a,WHITE<<4
        jr nz,$+4
        ld a,UI_INV
        push bc
        ld c,a
        ld a,b
        add a,a
        inc a
        ld b,a
        call job_entry
        ld de,C_SIZE
        add ix,de
        pop bc
        inc b
        ld a,b
        cp 4
        jr c,.row
.shown: ld a,b
        ld (job_n),a
        call .chosen
        call job_about
        call wait_release
        call fe_reset
.loop:  call wait_field
        call fe_keys
        ld c,a
        bit 4,c
        jp nz,wait_release
        ld a,(mkt_sel)
        bit 2,c
        jr z,.nu
        or a
        jr z,.loop
        dec a
        jr .mv
.nu:    bit 3,c
        jr z,.nd
        inc a
        ld hl,job_n
        cp (hl)
        jr nc,.loop
.mv:    ld (mkt_sel),a
        jr .draw
.nd:    bit 1,c
        jr z,.loop
        call .chosen                    ; take it on
        ld a,(ix+C_KIND)
        cp K_FREIGHT
        jr nz,.room
        call hold_used
        add a,(ix+C_QTY)
        ld hl,holdmax
        cp (hl)
        jr z,.room
        jr c,.room
        ld a,MT_FULL
        ld bc,0*256+14
        call job_line
        ld hl,SFX_OUCH
        ld a,3
        call sfx
        jr .loop
.room:  push ix
        pop hl
        ld de,contract
        ld bc,C_SIZE
        ldir
        ld a,(contract+C_SYS)
        ld (target_sys),a
        ld a,(contract)
        cp K_FLEET
        jr nz,$+7
        ld a,1
        ld (fleet),a
        ld hl,SFX_BUY
.snd:   ld a,3
        call sfx
        jp .again
; the work in hand
.hand:  ld ix,contract
        ld bc,2*256+(WHITE<<4)
        call job_entry
        call job_about
        call wait_release
        call fe_reset
.h:     call wait_field
        call fe_keys
        bit 4,a
        jp nz,wait_release
        rra                             ; N: give it up
        jr nc,.h
        ld a,(contract)
        cp K_FLEET                      ; (the fleet's will be offered again)
        jr nz,$+6
        xor a
        ld (fleet),a
        xor a
        ld (contract),a
        call gen_offers
        ld hl,SFX_OUCH
        jr .snd
; IX -> the offer chosen
.chosen:
        ld a,(mkt_sel)
        add a,a
        ld e,a
        add a,a
        add a,e
        ld e,a
        ld d,0
        ld ix,offers
        add ix,de
        ret

; contract IX on rows B and B+1, the first in attr C
job_entry:
        push bc
        ld a,c
        ld c,1
        call clear_rows
        pop bc
        ld a,c
        ld (mk_attr),a
        ld c,b                          ; C = row
        push bc
        ld a,(ix+C_KIND)                ; COURIER  NORVAR         62
        add a,MT_KINDS-1
        call job_text
        ld b,0
        ld a,(mk_attr)
        call print_at
        ld a,(ix+C_SYS)
        call sys_name
        pop bc
        push bc
        ld b,11
        ld a,(mk_attr)
        call print_at
        pop bc
        push bc
        ld b,23
        call vaddr
        ld l,(ix+C_PAY)
        ld h,(ix+C_PAY+1)
        ld a,(mk_attr)
        ld c,a
        call print_cr10
        ld hl,txt_cr
        call print
        pop bc
        inc c                           ;   2.0 LY   3 JUMPS    8 UNITS
        push bc
        ld b,0
        call vaddr
        push de
        ld a,(ix+C_SYS)
        ld b,a
        ld a,(cur_sys)
        call sys_dist
        pop de
        ld c,WHITE<<4
        call print_tenths
        ld hl,txt_ly
        call print
        pop bc
        push bc
        ld b,11
        call vaddr
        ld c,WHITE<<4
        ld a,(ix+C_JUMPS)
        or a
        jr z,.free
        call print_dec3
        ld a,MT_JUMPS
        call job_text
        call print
.free:  pop bc
        ld a,(ix+C_QTY)
        or a
        ret z
        ld b,21
        call vaddr
        ld a,(ix+C_QTY)
        ld c,WHITE<<4
        call print_dec3
        ld a,(ix+C_KIND)                ; units, or (of three) the stage
        cp K_FREIGHT
        ld a,MT_UNITS
        jr z,$+4
        ld a,MT_STAGE
        call job_text
        jp print

; what contract IX is about, on rows 11 and 12
job_about:
        ld b,11
        ld c,4
        ld a,WHITE<<4
        call clear_rows
        ld a,(ix+C_KIND)
        add a,a
        add a,MT_ABOUT-2
        push af
        ld bc,0*256+11
        call job_line
        pop af
        inc a
        ld bc,0*256+12
        jp job_line

txt_jobs:       db "CONTRACTS - ",0
txt_jhelp:      db "S/X CHOOSE M TAKE IT SPACE DONE",0
txt_jgive:      db "N GIVE IT UP   SPACE DONE",0
txt_cr:         db " CR",0
