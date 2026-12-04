; =====================================================================
;  screens.asm - title (the ARGOSY logo, spinning ships, the waltz),
;  game over
; =====================================================================

title_screen:
        ld a,WHITE<<4
        call cls
        ld a,1
        ld (display_kind),a
        call snd_fl                     ; the waltz on the tracker: it needs
        ld a,(trk_on)                   ; the waltz, from the top unless it
        or a                            ; is playing, and once only
        jr nz,$+5
        ld (tune_done),a
        ld a,1
        ld (mus_once),a
        call waltz_on
        ld hl,objects
        ld de,objects+1
        ld bc,MAXOBJ*OBJSZ-1
        ld (hl),0
        ldir
        ld a,T_DART
        ld (title_ship),a
        call fe_reset
        ld a,1
        ld (state),a                    ; no crosshair
        xor a
        ld (title_ang),a
        ld hl,tstars                    ; stars at random places
        ld b,2*NTSTARS
.st:    push hl
        call rand
        pop hl
        ld (hl),a
        inc hl
        djnz .st
        call .newship
        ld hl,330                       ; then the attract sequence
        ld (att_t),hl
.loop:  call wait_frame
        call .spin
        ld hl,frame
        inc (hl)
        ld hl,title_t
        dec (hl)
        call z,.next
        call getkey                     ; L: load a saved pilot
        cp 'L'
        jr nz,.nl
        ld a,1
        ld (load_req),a
        jr .start
.nl:    cp 'J'                          ; J: joystick on / off
        jr nz,.nj
        call joy_toggle
        ld a,1                          ; (the line below is redrawn)
        ld (text_dirty),a
        call wait_release
        ld hl,330                       ; a fresh wait before the demo
        ld (att_t),hl
.nj:    call read_flight
        and K_FIRE+K_FAST               ; SPACE, A or the joystick's fire
        jr nz,.start
        ld a,(tune_done)                ; the music is over: on with the show
        or a
        jr nz,.over
        ld hl,(att_t)
        dec hl
        ld (att_t),hl
        ld a,h
        or l
        jr nz,.loop
.over:  xor a                           ; Z: on to the next thing
        ret
.start: call mus_stop
        call snd_fe
        or 1
        ret
.next:  ld a,(title_ship)
        inc a
        cp T_SEEKER
        jr c,$+4
        ld a,T_STATION
        ld (title_ship),a
.newship:
        ld ix,objects
        ld a,(title_ship)
        ld (ix+O_TYPE),a
        ld hl,.tz-1                 ; as near as fits under the logo
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld l,(hl)
        ld h,0
        add hl,hl
        ld (ix+O_Z),l
        ld (ix+O_Z+1),h
        srl h                           ; y = -z / 16
        rr l
        srl l
        srl l
        srl l
        xor a
        sub l
        ld (ix+O_Y),a
        ld (ix+O_Y+1),-1
        ld a,128                        ; two turns each
        ld (title_t),a
        ret

; half the distance: the station, dart, mantis, raptor, hauler, warden,
; asteroid
.tz:
        db 164,70,74,108,96,67,99

; one step of the spin: the stars drift by (near ones faster), then
; the next of 64 orientations, in the ship's own colour, under the logo
.spin:  ld a,WHITE
        call set_col
        ld hl,tstars
        ld b,NTSTARS
.sl:    ld a,(hl)                       ; x (0..255: 80 dots + off screen)
        sub 1
        bit 0,b
        jr z,$+4
        sub 1                           ; every other star is nearer
        ld (hl),a
        inc hl
        cp 80
        jr nc,.sn
        push bc
        push hl
        ld b,a
        ld a,(hl)                       ; y: dot rows 12..35
        and 1Fh
        cp 24
        jr c,$+4
        sub 12
        add a,12
        ld c,a
        call plot
        pop hl
        pop bc
.sn:    inc hl
        djnz .sl
        ld a,(title_ang)
        inc a
        and 63
        ld (title_ang),a
        ld l,a
        ld h,0
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,de                       ; * 9
        ld de,SPIN
        add hl,de
        call fetch_name
        ld de,objects+O_SIDE            ; bytes -> words (high bytes)
        ld b,9
.sp:    xor a
        ld (de),a
        inc de
        ld a,(hl)
        ld (de),a
        inc de
        inc hl
        djnz .sp
        ld a,(title_ship)
        ld hl,TYPE_COL-1
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        call set_col
        ld ix,objects
        call draw_obj
        jp present

; ---------------------------------------------------------------------
gameover_screen:
        ld hl,TRK_OVER
        call trk_play
        ld a,WHITE<<4
        call cls
        ld hl,OVER_ART
        ld de,MENU_CELLS+3*40
        ld bc,4*256+32
        call raw_block
        ld a,SG_RED
        ld (ui_c),a
        ld c,1
        call ui_stripe
        ld c,9
        call ui_stripe
        ld hl,txt_kills2
        ld bc,12*256+11
        call ui_label
        ld a,(kills)
        call print_dec3
        call rank_of
        ld hl,RANK_NAMES
        call nth_str
        ld c,13
        ld a,WHITE<<4
        call print_centre
        ld b,200
.w:     push bc
        call wait_field
        pop bc
        djnz .w
        call mus_stop
        jp wait_release

