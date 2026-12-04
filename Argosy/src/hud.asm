; Native cockpit, drawn into the same packed page as the flight geometry.
LINE_ATTR equ BLUE<<4
TITLE_ATTR equ CYAN<<4
; =====================================================================
;  hud.asm - the cockpit.  It has one buffer (LOWBUF), kept from frame
;  to frame: gauges are redrawn when their reading changes, the scanner's
;  dots are wiped one by one from the bezel, and the interrupt copies it
;  to the screen only when something did change.
; =====================================================================
hud_frame:
        ld a,2
        ld (display_kind),a
        ld a,1
        ld (hud_new),a
        ret
hud_update:
        call msg_tick
        call wait_low
        ld a,(draw_bank)
        push af
        ld a,high FRAME_A
        ld (draw_bank),a
        ld a,(hud_new)
        or a
        call nz,.fresh
        call .draw
        pop af
        ld (draw_bank),a
        ld hl,hud_dirty
        ld a,(hl)
        ld (hl),0
        or a
        ret z
        ld (up_low),a
        ret
.fresh: ld hl,cockpit_bezel
        ld de,LOWBUF
        ld bc,21*32
        call fetch_block
        ld hl,gauge_was
        ld b,8
.ff:    ld (hl),$ff
        inc hl
        djnz .ff
        xor a
        ld (hud_new),a
        ld (dots),a
        inc a
        ld (hud_dirty),a
        ret
.draw:  ld hl,hitflash                  ; hit: the top edge goes red
        ld a,(hl)
        or a
        jr z,.calm
        dec (hl)
        ld a,$ff
        jr .edge
.calm:  ld a,$55                        ; (its top edge is yellow)
.edge:  ld hl,flash_on
        cp (hl)
        jr z,.meters
        ld (hl),a
        ld hl,LOWBUF
        ld b,32
.flash: ld (hl),a
        inc l
        djnz .flash
        ld a,1
        ld (hud_dirty),a
.meters:
        ld ix,gauge_was
        ld bc,10*256+45
        ld a,(max_speed)
        ld e,a
        ld a,(speed)
        ld d,5
        call scaled_gauge
        ld bc,10*256+50
        ld a,(shield)
        ld d,1
        call gauge
        ld bc,10*256+55
        ld a,(energy)
        ld d,1
        call gauge
        ld bc,10*256+60
        ld a,(heat)
        ld d,3
        call gauge
        ld bc,102*256+45
        ld a,(max_fuel)
        ld e,a
        ld a,(fuel)
        ld d,1
        call scaled_gauge
        ld bc,102*256+50
        ld a,(temp)
        ld d,3
        call gauge
        ld bc,102*256+55
        ld a,(seek_max)
        ld e,a
        ld a,(seekers)
        ld d,5
        call scaled_gauge
        ld bc,102*256+60
        ld e,45
        ld a,(hyper_t)
        ld d,5
        call scaled_gauge
        ; the scanner: wipe last frame's dots
        ld a,(dots)
        or a
        jr z,.wiped
        ld b,a
        ld (hud_dirty),a
        call map_display
        ld hl,dot_list
.wipe:  ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        push hl
        ld hl,cockpit_bezel-LOWBUF
        add hl,de
        ld a,(hl)
        ld (de),a
        pop hl
        djnz .wipe
        call map_game
        xor a
        ld (dots),a
.wiped: ld hl,dot_list
        ld (dot_ptr),hl
        ld ix,objects
        ld b,MAXOBJ
.contact:
        push bc
        ld a,(ix+O_TYPE)
        or a
        jp z,.next
        cp T_DEBRIS
        jp z,.next
        cp T_STATION
        ld d,0
        jr nz,.position
        ld a,(frame)
        and 4
        jp z,.next
        inc d
.position:
        ld a,(ix+O_X+1)
        xor $80
        cp 100
        jr nc,.positive
        bit 0,d
        jr z,.next
        ld a,100
.positive: sub 100
        cp 57
        jr c,.in_range
        bit 0,d
        jr z,.next
        ld a,56
.in_range:
        ld b,a                          ; * 3/4, about the middle
        srl a
        srl a
        neg
        add a,b
        add a,35
        ld b,a
        ld a,(ix+O_Z+1)                 ; its place on the plane
        sra a
        sra a
        neg
        add a,6
        ld e,12
        call clamp_axis
        jr c,.next
        add a,48
        ld c,a
        ld a,0
        call hostile
        jr nc,.ink
        ld a,(frame)
        and 2
        ld a,3
        jr z,.ink
        ld a,1
.ink:   call scope_pen
        ld a,(ix+O_Y+1)                 ; and a stalk up or down to it
        ld e,-1
        or a
        jp p,.up
        neg
        ld e,1
        dec a                           ; (-1: level, near enough)
.up:    cp 6
        jr c,$+4
        ld a,5
        or a
        jr z,.blip
        ld d,a
.stalk: ld a,c                          ; (no farther than the rim: past row 63
        add a,e                         ; it would come round to the top)
        cp 62
        jr nc,.blip
        cp 46
        jr c,.blip
        push af
        call scope_dot
        pop af
        ld c,a
        dec d
        jr nz,.stalk
.blip:  ld a,c
        cp 62
        jr c,$+4
        ld c,61
        call scope_dot
        inc b
        call scope_dot
.next:  ld de,OBJSZ
        add ix,de
        pop bc
        dec b
        jp nz,.contact
        ; the station's dial: where to look for it
        ld hl,objects+O_X
        call vtb_fast                   ; dbx, dby, dbz, the largest 51..100
        ld a,(dbx)                      ; -5..5 pixels across
        ld b,a
        sra a
        sra a
        sub b
        neg
        sra a
        sra a
        sra a
        sra a
        ld b,a
        ld a,(dby)                      ; -3..3 down
        sra a
        sra a
        sra a
        sra a
        sra a
        neg
        ld c,a
        ld a,(dbz)
        or a
        ld a,3                          ; behind us: red
        jp m,.pip
        ld a,b                          ; ahead, and dead centre?
        inc a
        cp 2
        jr nc,.off
        ld a,c
        inc a
        cp 2
        jr nc,.off
        ld a,(objects+O_NOSE+5)         ; does its slot face us, too?
        add a,56                        ; (nose.z <= -56/64)
        rla
        ld hl,.dock_icon                 ; the station, slot and all, in yellow
        ld a,1
        jr c,.icon
        ld hl,.back_icon                 ; its outline, in red: the wrong side
        ld a,3
.icon:  call scope_pen
        ld c,51
.iy:    ld b,88
        ld a,(hl)
        inc hl
        ld e,a
.ix:    sla e
        push hl
        call c,scope_dot
        pop hl
        inc b
        ld a,b
        cp 96
        jr c,.ix
        inc c
        ld a,c
        cp 57
        jr c,.iy
        ret
.dock_icon:      db %00111100,%01111110,%11000011,%11000011,%01111110,%00111100
.back_icon:      db %00111100,%01000010,%10000001,%10000001,%01000010,%00111100
.off:   ld a,1                          ; ahead, off to a side: yellow
.pip:   call scope_pen
        ld a,b
        add a,91
        ld b,a
        ld a,c
        add a,53
        ld c,a
        call scope_dot
        inc b
        call scope_dot
        inc c
        call scope_dot
        dec b
; a dot on the scanner, noted so that it can be wiped
scope_dot:
        push de
        call pixel_addr
        ex de,hl
        ld hl,(dot_ptr)
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        ld (dot_ptr),hl
        ld hl,dots
        inc (hl)
        ld a,1
        ld (hud_dirty),a
        jp native_pixel.at              ; (pops DE)
clamp_axis:
        cp e
        jr z,.inside
        jr c,.inside
        bit 0,d
        scf
        ret z
        bit 7,a
        ld a,e
        jr z,.inside
        xor a
.inside:or a
        ret
scope_pen:
        push hl
        ld hl,.inks
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ld a,(hl)
        ld (pixel_ink+1),a
        pop hl
        ret
.inks:  db 0,$55,$aa,$ff
; Fill ceil(16 * value / capacity) pixels. All hull capacities fit
; in seven bits, so doubling a fractional remainder fits in A.
scaled_gauge:
        call scale16
        ld a,l
        jr gauge_pixels
; L = ceil(16 * A / E), 0..16
scale16:
        ld l,0
        or a
        ret z
        cp e
        ld l,16
        ret nc
        ld l,0
        rept 4
        sla l
        add a,a
        cp e
        jr c,$+4
        sub e
        inc l
        endr
        or a
        ret z
        inc l
        ret
gauge:
        add a,3
        srl a
        srl a
        cp 17
        jr c,$+4
        ld a,16
; A = pixels lit, B, C = the track's left end, D = ink; IX -> what this
; gauge showed last
gauge_pixels:
        cp (ix+0)
        jr z,.same
        ld (ix+0),a
        ld e,a
        ld a,1
        ld (hud_dirty),a
        push bc                         ; the empty track again
        push de
        call pixel_addr
        call map_display
        ex de,hl
        ld hl,cockpit_bezel-LOWBUF
        add hl,de
        ld a,2
.track: ld bc,5
        ldir
        ld c,27
        add hl,bc
        ex de,hl
        add hl,bc
        ex de,hl
        dec a
        jr nz,.track
        call map_game
        pop de
        pop bc
        ld a,d                          ; yellow, but red when it runs low
        dec a
        ld a,d
        jr nz,.pen
        ld a,e
        cp 5
        ld a,d
        jr nc,.pen
        ld a,3
.pen:   and 3
        call scope_pen
        ld a,e
        or a
        jr z,.same
.fill:  call native_pixel
        inc c
        call native_pixel
        dec c
        inc b
        dec e
        jr nz,.fill
.same:  inc ix
        ret
; HL -> 5 display-code digits at (DE)
dec5:
        ld bc,-10000
        call .d
        ld bc,-1000
        call .d
        ld bc,-100
        call .d
        ld bc,-10
        call .d
        ld bc,-1
.d:     ld a,20h-1
.s:     inc a
        add hl,bc
        jr c,.s
        sbc hl,bc
        ld (de),a
        inc de
        ret

hostile:
        bit 1,(ix+O_FLAG)               ; police on the hunt
        scf
        ret nz
        ld e,a
        ld a,(ix+O_TYPE)
        cp T_SEEKER
        jr z,.sk
        sub T_DART                      ; dart, mantis, raptor
        cp T_RAPTOR-T_DART+1
        ld a,e
        ret
.sk:    ld a,(ix+O_AIM)
        cp 0FFh
        ld a,e
        scf
        ret z
        or a
        ret
