; =====================================================================
;  views.asm - front, rear, left and right views (keys 1-4) and the
;  function-key screens: F1 help, F2 galaxy chart, F3 nearby systems,
;  F4 system data
;
;  A view is drawn by turning every world vector into that camera for
;  the length of render (and back): ships, the planet, the sun and the
;  dust.  The physics, lasers, scanner and compass stay in the front
;  view.  Lasers fire only from the front view.
; =====================================================================

FK_F1           equ 80h                 ; keyboard row 9
FK_F2           equ 40h
FK_F3           equ 20h
FK_F4           equ 10h
LCX             equ 05C00h              ; nearby map: each system's dot
LCY             equ 05D00h              ; (LCX = FFh: off the map)

; A = the function keys newly pressed (FK_ bits)
fkeys_new:
        ld a,3                          ; I, O, P (as in Spectrum Elite)
        call key_row
        cpl
        ld c,0
        bit 7,a
        jr z,$+4
        set 6,c                         ; I: the galactic chart (F2)
        bit 1,a
        jr z,$+4
        set 5,c                         ; O: the local chart (F3)
        bit 0,a
        jr z,$+4
        set 4,c                         ; P: data on the system (F4)
        ld a,9
        call key_row
        cpl
        and 0F0h
        or c
        ld b,a
        ld a,(fk_prev)
        cpl
        and b
        ld c,a
        ld a,b
        ld (fk_prev),a
        ld a,c
        ret

; ---------------------------------------------------------------------
; in flight (not the demo): 1-4 choose the view, F1-F4 the screens
; ---------------------------------------------------------------------
flight_keys:
        ld a,(autoplay)
        or a
        ret nz
        ld a,5                          ; row 5: 1 (bit 7) .. 4 (bit 4)
        call key_row
        cpl
        ld c,0FFh
        bit 7,a
        jr z,$+4
        ld c,0
        bit 6,a
        jr z,$+4
        ld c,1
        bit 5,a
        jr z,$+4
        ld c,2
        bit 4,a
        jr z,$+4
        ld c,3
        bit 3,a
        jr z,$+4
        ld c,4
        ld a,c
        cp 0FFh
        jr z,.fk
        ld hl,view
        cp (hl)
        jr z,.fk
        ld (hl),a
        add a,a
        ld e,a
        ld d,0
        ld hl,VIEW_NAMES
        add hl,de
        ld a,(hl)
        inc hl
        ld h,(hl)
        ld l,a
        call message
.fk:    call fkeys_new
        or a
        ret z
        push af
        call sfx_stop
        pop af
        call fk_screen
        ; back to flight: the whole screen again
        ld a,WHITE<<4
        call cls
        call hud_frame
        jp wait_release

VIEW_NAMES:     dw txt_vfront,txt_vrear,txt_vleft,txt_vright,txt_vchase

; A = FK_ bits: open the first screen named.  On a screen, I / O / P
; (F1-F4) flick straight to another one; its own key again goes back.
fk_screen:
        push af
        xor a
        ld (fk_next),a
        pop af
        call .one
        ld a,(fk_next)
        or a
        jr nz,fk_screen
        ret
.one:   ld hl,fk_cur
        ld (hl),80h
        bit 7,a
        jp nz,help_screen
        ld (hl),40h
        bit 6,a
        jp nz,chart_screen
        ld (hl),20h
        bit 5,a
        jp nz,local_screen
        ld (hl),10h
        jp sysinfo_screen

; on a screen: C if a function key was pressed (leave; fk_next = the
; screen to open next, 0 for the one we are on: back)
fk_switch:
        ld a,(state)                    ; in flight, 1-4 go straight back
        or a                            ; to that view
        jr nz,.fk
        ld a,5
        call key_row
        and 0F0h
        cp 0F0h
        jr z,.fk
        ld c,0                          ; 1 (bit 7) .. 4 (bit 4): that view
.v:     add a,a
        jr nc,.vs
        inc c
        jr .v
.vs:    ld a,c
        ld (view),a
        xor a
        ld (fk_next),a
        scf
        ret
.fk:    call fkeys_new
        or a
        ret z
        ld hl,fk_cur
        ld b,a
        ld a,(hl)
        cpl
        and b
        ld (fk_next),a
        scf
        ret

; ---------------------------------------------------------------------
; view_xf: turn the world into view A's camera (1 rear, 2 left,
; 3 right); view_unxf turns it back
; ---------------------------------------------------------------------
view_unxf:
        ld a,(view)
        cp 2
        jr c,view_xf                    ; front and rear undo themselves
        cp 4
        jr z,view_back
        xor 1                           ; left <-> right
view_xf:
        or a
        ret z
        cp 4
        jp nz,view_turn
        ld de,CHASE_Z                   ; from behind and above: all else is
        call shift_z                    ; farther on and lower
        ld de,-CHASE_Y
        jr shift_y
view_back:
        ld de,-CHASE_Z
        call shift_z
        ld de,CHASE_Y
; DE added to every object's y and the dust's
shift_y:
        ld ix,objects
        ld b,MAXOBJ
.o:     ld l,(ix+O_Y)
        ld h,(ix+O_Y+1)
        add hl,de
        ld (ix+O_Y),l
        ld (ix+O_Y+1),h
        push de
        ld de,OBJSZ
        add ix,de
        pop de
        djnz .o
        ld hl,dust+2
        ld b,NDUST
        jp shift_z.d

CHASE_Z         equ 190
CHASE_Y         equ 42
; our ship, as the chase view sees it: IX = own.  It banks and pitches as
; we steer.
own_ship:
        ld ix,own
        ld a,(hull)
        ld hl,OWN_TYPES
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld (ix+O_TYPE),a
        ld (ix+O_FLAG),80h              ; ours: green
        ld (ix+O_X),0
        ld (ix+O_X+1),0
        ld (ix+O_Y),-CHASE_Y
        ld (ix+O_Y+1),-1
        ld (ix+O_Z),CHASE_Z
        ld (ix+O_Z+1),0
        call ori_forward
        ld a,(keys)
        rra
        push af
        ld a,3
        call c,roll_from_side           ; left
        pop af
        rra
        push af
        ld a,3
        call c,roll_to_side             ; right
        pop af
        rra
        push af
        ld a,3
        call c,pitch_down
        pop af
        rra
        ld a,3
        jp c,pitch_up
        ret
OWN_TYPES:      db T_DART,T_RAPTOR,T_HAULER,T_MANTIS

view_turn:
        ld (xf_m),a
        ld ix,objects
        ld b,MAXOBJ
.o:     push bc
        ld a,(ix+O_TYPE)
        or a
        jr z,.n
        push ix
        pop hl
        ld de,O_X
        add hl,de
        ld b,4                          ; position, side, roof, nose
.v:     push bc
        call xf1
        pop bc
        djnz .v
.n:     ld de,OBJSZ
        add ix,de
        pop bc
        djnz .o
        ld hl,planet
        call xf1
        ld hl,moon
        call xf1
        ld hl,sunv
        call xf1
        ld hl,dust
        ld b,NDUST
.d:     push bc
        call xf1
        pop bc
        djnz .d
        ret

; HL -> (x, y, z) words: turn them for view (xf_m); HL -> the next
xf1:    push hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (xf_x),de
        inc hl
        inc hl
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        ld (xf_z),de
        ld a,(xf_m)
        cp 1
        jr nz,.lr
        ld hl,(xf_x)                    ; rear: x = -x, z = -z
        call neg_hl
        ld (xf_x),hl
        ld hl,(xf_z)
        call neg_hl
        ld (xf_z),hl
        jr .st
.lr:    ld hl,(xf_x)
        ld de,(xf_z)
        cp 2
        jr nz,.rt
        ld (xf_x),de                    ; left: x = z, z = -x
        call neg_hl
        ld (xf_z),hl
        jr .st
.rt:    ld (xf_z),hl                    ; right: x = -z, z = x
        ex de,hl
        call neg_hl
        ld (xf_x),hl
.st:    pop hl
        ld de,(xf_x)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        inc hl
        inc hl
        ld de,(xf_z)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ret

; ---------------------------------------------------------------------
; F1: help - every key, as key caps.  The attract sequence shows it
; too (handbook: until a key or a while; NZ on a key).
; ---------------------------------------------------------------------
handbook:
        ld a,1
        jr help_show
help_screen:
        xor a
help_show:
        ld (hp_timed),a
        xor a
.page:  ld (hp_page),a
        ld hl,txt_help
        ld de,txt_hmore
        or a
        jr z,$+5
        ld de,txt_anykey
        ld a,SG_BUFF
        call ui_frame
        ld a,(hp_page)
        or a
        ld hl,HELP_TIPS
        jr nz,.it
        ld c,9
        call ui_stripe
        ld hl,HELP_ITEMS
.it:    push hl
        call wait_page                  ; (a page is free while a menu shows)
        pop hl
        ld de,FRAME_A
        ld bc,512
        call fetch_block
        ld hl,FRAME_A
        call ui_items
        call wait_release
        ld bc,225                       ; (the attract sequence: 4.5 s each)
.k:     push bc
        call wait_field
        call fk_switch
        pop bc
        jp c,wait_release
        push bc
        call anykey
        pop bc
        jr nz,.key
        ld a,(hp_timed)
        or a
        jr z,.k
        ld a,(tune_done)                ; (the attract sequence: music over)
        or a
        jr nz,.over
        dec bc
        ld a,b
        or c
        jr nz,.k
        ld a,(hp_page)
        xor 1
        jr nz,.page
.over:  xor a
        ret                             ; Z: timed out
.key:   call wait_release
        ld a,(hp_timed)
        or a
        ret nz
        ld a,(hp_page)                  ; reading: on to the second page
        xor 1
        jr nz,.page
        or 1
        ret

txt_help:       db "PILOT'S HANDBOOK",0
txt_hmore:      db "ANY KEY FOR MORE",0
; ---------------------------------------------------------------------
; F3: the systems near us, zoomed in (a galaxy unit is a dot), names on
; those within reach, the fuel circle; cursors choose the jump target
; ---------------------------------------------------------------------
local_screen:
        ld hl,txt_local
        ld de,txt_chelp
        ld a,SG_CYAN
        call ui_mapframe
        ld a,(cur_sys)                  ; every system's place on this map
        ld l,a
        ld h,high SYS_GX
        ld a,(hl)
        ld (lc_gx),a
        ld h,high SYS_GY
        ld a,(hl)
        ld (lc_gy),a
        ld b,0
.bl:    ld l,b
        ld h,high SYS_GX
        ld a,(lc_gx)
        ld c,a
        ld a,(hl)
        sub c
        jr c,.nx
        cp VW/2
        jr nc,.off
        jr .okx
.nx:    cp 256-VW/2+1
        jr c,.off
.okx:   add a,VW/2
        ld d,a
        ld h,high SYS_GY
        ld a,(lc_gy)
        ld c,a
        ld a,(hl)
        sub c
        jr c,.ny
        cp VH/2
        jr nc,.off
        jr .oky
.ny:    cp 256-VH/2+1
        jr c,.off
.oky:   add a,VH/2
        ld h,high LCY
        ld (hl),a
        ld h,high LCX
        ld (hl),d
        jr .bn
.off:   ld h,high LCX
        ld (hl),0FFh
.bn:    inc b
        jr nz,.bl
        ld a,(target_sys)               ; the cursor on the target, if shown
        ld l,a
        ld h,high LCX
        ld a,(hl)
        cp 0FFh
        jr nz,.tc
        ld a,VW/2
        ld (ch_x),a
        ld a,VH/2
        ld (ch_y),a
        jr .ti
.tc:    ld (ch_x),a
        ld h,high LCY
        ld a,(hl)
        ld (ch_y),a
.ti:    call chart_info
        call wait_release
        call fe_reset
.draw:
        ld hl,LCX                       ; every star on the map, in its colour
.st:    ld a,(hl)
        cp 0FFh
        jr z,.sn
        ld b,a
        inc h
        ld c,(hl)
        dec h
        push hl
        ld h,high SYS_LOOK
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and 7
        call set_col
        call plot
        pop hl
.sn:    inc l
        jr nz,.st
        ld hl,VW/2                      ; the fuel circle (a unit is 0.4 ly)
        ld (ccx),hl
        ld hl,VH/2
        ld (ccy),hl
        ld a,GREEN
        call set_col
        ld a,(fuel)
        srl a
        srl a
        cp 2
        jr nc,$+4
        ld a,2
        call circle
        ld a,YELLOW
        call set_col
        ld a,(ch_x)
        ld b,a
        ld a,(ch_y)
        ld c,a
        call chart_screen.cross
        call present
        call lc_names
        ld a,1
        ld (split_dirty),a
.loop:  call wait_field
        call fk_switch
        jp c,wait_release
        call fe_keys
        ld c,a
        bit 4,c
        jp nz,wait_release
        ld a,c
        and K_DIRS
        jr z,.loop
        call .step                      ; two dots a step: a unit is a dot
        call .step
        call lc_nearest
        cp 0FFh
        jp z,.draw
        ld hl,target_sys
        cp (hl)
        jp z,.draw
        ld (hl),a
        call chart_info
        jp .draw
.step:  ld hl,ch_x
        bit 0,c
        jr z,$+7
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        bit 1,c
        jr z,$+8
        ld a,(hl)
        cp VW-1
        jr nc,$+3
        inc (hl)
        ld hl,ch_y
        bit 2,c
        jr z,$+7
        ld a,(hl)
        or a
        jr z,$+3
        dec (hl)
        bit 3,c
        jr z,$+8
        ld a,(hl)
        cp VH-1
        jr nc,$+3
        inc (hl)
        ret

; names beside the systems in jump range (after present, into MENU_CELLS)
lc_names:
        ld a,7
        ld (display_kind),a
        xor a
        ld (label_count),a
        ld b,0
.loop:  push bc
        ld l,b
        ld h,high LCX
        ld a,(hl)
        cp $ff
        jr z,.next
        ld a,(cur_sys)
        push bc
        call sys_dist
        pop bc
        ld a,(fuel)
        cp l
        jr c,.next
        ld a,(label_count)
        cp 32
        jr nc,.next
        ld l,a
        inc a
        ld (label_count),a
        ld h,0
        ld de,map_labels
        add hl,de
        ld (hl),b
.next:  pop bc
        inc b
        jr nz,.loop
        ret

; A = the shown system nearest the cursor (FFh: none within 12 dots)
lc_nearest:
        ld a,0FFh
        ld (nr_best),a
        ld a,13
        ld (lc_bd),a
        ld b,0
.l:     ld l,b
        ld h,high LCX
        ld a,(hl)
        cp 0FFh
        jr z,.n
        ld hl,ch_x
        sub (hl)
        jr nc,$+4
        neg
        ld c,a
        ld l,b
        ld h,high LCY
        ld a,(hl)
        ld hl,ch_y
        sub (hl)
        jr nc,$+4
        neg
        add a,c
        jr c,.n
        ld hl,lc_bd
        cp (hl)
        jr nc,.n
        ld (hl),a
        ld a,b
        ld (nr_best),a
.n:     inc b
        jr nz,.l
        ld a,(nr_best)
        ret

txt_local:      db "NEARBY SYSTEMS",0

; ---------------------------------------------------------------------
; F4: this system - its planet and sun, and the facts
; ---------------------------------------------------------------------
sysinfo_screen:
        ld hl,txt_sysdata               ; the text under the picture
        ld a,(cur_sys)
        call ui_title2
        ld de,txt_anykey
        ld a,SG_MAGENTA
        call ui_mapframe
        ; the picture: the planet near, lit by its sun from its side
        ld hl,planet                    ; (kept, and put back after)
        ld de,si_save
        ld bc,6
        ldir
        ld hl,sunv
        ld bc,6
        ldir
        ld hl,moon
        ld bc,6
        ldir
        ld hl,SI_PLANET                 ; (and its moon, if it has one)
        ld de,planet
        ld bc,12
        ldir
        ld a,(cur_sys)
        and 3
        ld e,a
        add a,a
        add a,e
        add a,a
        ld e,a
        ld d,0
        ld hl,SUN0
        add hl,de
        ld de,sunv
        ld bc,6
        ldir
        ld a,(cur_sys)                  ; (docked before any flight too)
        ld l,a
        ld h,high SYS_MOON
        ld a,(hl)
        ld (mn_on),a
        call moon_prep
        call planet_prep
        call span_clear
        ld hl,(sun_d)                   ; (the sun from afar, wherever we are)
        push hl
        ld hl,7FFFh
        ld (sun_d),hl
        call bodies_draw
        pop hl
        ld (sun_d),hl
        xor a
        ld (pl_on),a
        call present
        ld hl,si_save
        ld de,planet
        ld bc,6
        ldir
        ld de,sunv
        ld bc,6
        ldir
        ld de,moon
        ld bc,6
        ldir
        ; the facts
        ld a,(cur_sys)
        call sys_lines
        ld a,(sun_col)
        ld de,MENU_CELLS+(MAP_ROW+4)*40
        ld hl,STAR_NAMES
        call print_nth
        ld a,(mn_on)
        or a
        ld hl,txt_nomoon
        jr z,$+5
        ld hl,txt_one
        ld de,MENU_CELLS+(MAP_ROW+4)*40+18
        call print
        ld a,5
        ld (display_kind),a
        call wait_release
.k:     call wait_field
        call fk_switch
        jp c,wait_release
        call anykey
        jr z,.k
        jp wait_release

SI_PLANET:      dw 3600,-2400,12000     ; near, below and right of centre
SI_MOON:        dw -9400,4700,15000     ; (follows SI_PLANET) up and left
txt_nomoon:     db "NO MOON",0
txt_one:        db "ONE MOON",0
txt_sysdata:    db "SYSTEM DATA - ",0
txt_anykey:     db "ANY KEY TO GO ON",0
