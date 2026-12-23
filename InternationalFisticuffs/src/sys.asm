; ============================================================================
;  SYSTEM: start-up, banked frame install, tables, interrupt, controls,
;  sound, frame pacing, quit
; ============================================================================

; ---------------------------------------------------------------------------
; draw tables: at each transform page T: T = byte transform, T+1 = mask
; ---------------------------------------------------------------------------
build_tables:
        ; colour pages: sprite colour 3 (the outline) is drawn as screen
        ; colour 0; player 2's body colour 2 becomes 3
        ld hl,XF_ID*256
.id:    ld a,l
        call outl4
        ld (hl),a
        inc l
        jr nz,.id
        ld hl,XF_FLIP*256
.fl:    ld a,l
        call flip4
        call outl4
        ld (hl),a
        inc l
        jr nz,.fl
        ld hl,XF_RED*256
.rd:    ld a,l
        call outl4
        call red4
        ld (hl),a
        inc l
        jr nz,.rd
        ld hl,XF_FRED*256
.fr:    ld a,l
        call flip4
        call outl4
        call red4
        ld (hl),a
        inc l
        jr nz,.fr
        ; mask pages, by source byte: plain and mirrored
        ld hl,(XF_ID+1)*256
.mk:    ld a,l
        call mask4
        ld (hl),a
        inc l
        jr nz,.mk
        ld hl,(XF_FLIP+1)*256
.mf:    ld a,l
        call flip4
        call mask4
        ld (hl),a
        inc l
        jr nz,.mf
        ld hl,(XF_ID+1)*256
        ld de,(XF_RED+1)*256
        ld bc,256
        ldir
        ld hl,(XF_FLIP+1)*256
        ld de,(XF_FRED+1)*256
        ld bc,256
        ldir
        ret

outl4:  ; pixel colour 3 -> 0
        ld c,a
        rrca
        and c
        and $55                 ; a bit for each pixel that is 11
        ld e,a
        add a,a
        or e
        cpl
        and c
        ret

flip4:  ; A = byte with its 4 pixels in reverse order
        ld c,a
        ld b,4
        ld e,0
.l:     ld a,c
        and 3
        sla e
        sla e
        or e
        ld e,a
        srl c
        srl c
        djnz .l
        ld a,e
        ret

red4:   ; pixel colour 2 -> 3:  A | ((A & $AA) >> 1)
        ld c,a
        and $AA
        rrca
        or c
        ret

mask4:  ; 11 for every 00 pixel
        ld c,a
        ld e,0
        ld b,4
.l:     sla e
        sla e
        ld a,c
        and $C0
        jr nz,.n
        ld a,e
        or 3
        ld e,a
.n:     sla c
        sla c
        djnz .l
        ld a,e
        ret

; ---------------------------------------------------------------------------
; INTERRUPT (once per field).  The VZ's interrupt line stays low for the
; whole 56-line field sync, so interrupts may only be re-enabled after it.
; If a frame is ready, it is copied from SB to video RAM here: the copy starts
; at the top of field sync, well ahead of the beam, so it never tears.
; ---------------------------------------------------------------------------
isr:
        push af
        push bc
        push de
        push hl
        ld a,(frame_ready)
        or a
        jr z,.nocopy
        call copy_out
        ld a,(copy_full)        ; (a whole screen takes two fields)
        ld (frame_ready),a
.nocopy:
        call read_inputs
        call sfx_tick
        ld hl,fieldcnt
        inc (hl)
        ld hl,(fields)
        inc hl
        ld (fields),hl
        ld a,1
        ld (irqflag),a
        ; keep the sound going until field sync ends
        ld a,(sfx_mode)
        or a
        call nz,isr_audio
.fs:    ld a,(LATCH)
        rla
        jr nc,.fs
        pop hl
        pop de
        pop bc
        pop af
        ei
        reti

; copy_out: SB -> VRAM for the HUD rows (if flagged) and rows copy_top..copy_bot-1
copy_out:
        ld a,(copy_full)
        or a
        jr z,.part
        ; All 64 rows do not fit before the picture starts (the last ten or so
        ; would show as snow), so: rows 0-31 now, 32-63 in the next field.
        dec a
        jr nz,.rest
        ld (copy_hud),a
        ld a,2
        ld (copy_full),a
        ld hl,SB
        ld de,VRAM
        ld b,32
        jr .fl
.rest:  xor a
        ld (copy_full),a
        ld hl,SB+32*32
        ld de,VRAM+32*32
        ld b,32
.fl:    call ldi32
        djnz .fl
        ret
.part:  ld a,(copy_hud)
        or a
        jr z,.nohud
        xor a
        ld (copy_hud),a
        ld hl,SB
        ld de,VRAM
        ld b,HUDROWS
.hl:    call ldi32
        djnz .hl
.nohud: ld a,(copy_low)
        or a
        jr z,.nolow
        xor a
        ld (copy_low),a
        ld hl,SB+56*32
        ld de,VRAM+56*32
        ld b,8
.lw:    call ldi32
        djnz .lw
.nolow: ld a,(copy_top)
        ld (rc_top),a
        ld a,(copy_bot)
        ld (rc_bot),a
        ld a,(copy_l)
        ld (rc_l),a
        ld a,(copy_r)
        ld (rc_r),a
        ld hl,SB
        ld de,VRAM
        jp rect_copy

; rect_copy: copy the rectangle rows rc_top..rc_bot-1, byte columns
; rc_l..rc_r-1 from the screen-sized area at HL to the one at DE (both
; page aligned).  Wide rectangles copy whole rows in one run.
rect_copy:
        ld a,(rc_bot)
        ld b,a
        ld a,(rc_top)
        ld c,a
        ld a,b
        sub c
        ret z
        ret c
        ld b,a                  ; rows
        ld a,(rc_r)
        ld c,a
        ld a,(rc_l)
        cp c
        ret nc                  ; empty
        ld a,c
        ld c,a
        ld a,(rc_l)
        neg
        add a,c                 ; width
        cp 24
        jr c,.narrow
        ; whole rows
        xor a
        ld (rc_l),a
        call .addr
.full:  call ldi32
        djnz .full
        ret
.narrow:
        add a,a
        ld c,a
        push hl
        push bc
        ld b,0
        ld hl,ldirow_end
        or a
        sbc hl,bc
        ld (.call+1),hl
        pop bc
        pop hl
        call .addr
.row:   push hl
        push de
        push bc
.call:  call ldirow_end
        pop bc
        pop de
        pop hl
        ld a,l
        add a,32
        ld l,a
        jr nc,$+3
        inc h
        ld a,e
        add a,32
        ld e,a
        jr nc,$+3
        inc d
        djnz .row
        ret
.addr:  ; HL, DE += rc_top*32 + rc_l
        ld a,(rc_top)
        push af
        and 7
        rrca
        rrca
        rrca
        ld c,a
        ld a,(rc_l)
        add a,c
        ld l,a
        ld e,a
        pop af
        rrca
        rrca
        rrca
        and $1F
        ld c,a
        ld a,h
        add a,c
        ld h,a
        ld a,d
        add a,c
        ld d,a
        ret

; 32 x LDI, entered part-way for shorter rows
ldirow:
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
ldirow_end:
        ret

; 32 x LDI (B is kept: LDI only counts BC down, and C wraps harmlessly)
ldi32:
        push bc
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        ldi
        pop bc
        ret

; ---------------------------------------------------------------------------
; CONTROLS, read every field.
;  pad bits: 0 up, 1 down, 2 left, 3 right, 4 button A, 5 button B
;  joystick 1: directions $2C, A = fire $2E, B = arm $2D
;  joystick 2: directions $29 and $23 together, A = fire $2B, B = arm $27
;  keys 1: W A S D + F (A) G (B)      keys 2: I J K L + ; (A) : (B)
;  system keys (skey): bit0 RETURN, bit1 SPACE, bit2 Q, bit3 T
; ---------------------------------------------------------------------------
JOYREST equ 16
read_inputs:
        ; ---- joystick 1
        in a,($2C)
        ld (raw_2c),a
        cpl
        and $0F
        cp $0F
        jr nz,.j1ok
        xor a                   ; all four at once = no interface / noise
        ld (joy_c1),a
.j1ok:  ld c,a
        in a,($2E)
        ld (raw_2e),a
        bit 4,a
        jr nz,.j1a
        set 4,c
.j1a:   in a,($2D)
        ld (raw_2d),a
        bit 4,a
        jr nz,.j1b
        set 5,c
.j1b:   ld hl,joy_c1
        call joy_trust
        ld (pad_j1),a
        ; ---- joystick 2
        in a,($29)
        ld (raw_29),a
        ld b,a
        in a,($23)
        ld (raw_23),a
        and b
        cpl
        and $0F
        cp $0F
        jr nz,.j2ok
        xor a
        ld (joy_c2),a
.j2ok:  ld c,a
        in a,($2B)
        ld (raw_2b),a
        bit 4,a
        jr nz,.j2a
        set 4,c
.j2a:   in a,($27)
        ld (raw_27),a
        bit 4,a
        jr nz,.j2b
        set 5,c
.j2b:   ld hl,joy_c2
        call joy_trust
        ld (pad_j2),a
        ; ---- keyboard rows
        ld a,($68FE)            ; row 0: R Q E . W T
        ld (kr0),a
        ld a,($68FD)            ; row 1: F A D CTRL S G
        ld (kr1),a
        ld a,($68BF)            ; row 6: U P I RETURN O Y
        ld (kr6),a
        ld a,($687F)            ; row 7: J ; K : L H
        ld (kr7),a
        ld a,($68EF)            ; row 4: M SPACE , - . N
        ld (kr4),a
        ; keys 1
        ld c,0
        ld a,(kr0)
        bit 1,a
        jr nz,$+4
        set 0,c                 ; W up
        ld a,(kr1)
        bit 1,a
        jr nz,$+4
        set 1,c                 ; S down
        bit 4,a
        jr nz,$+4
        set 2,c                 ; A left
        bit 3,a
        jr nz,$+4
        set 3,c                 ; D right
        bit 5,a
        jr nz,$+4
        set 4,c                 ; F = A
        bit 0,a
        jr nz,$+4
        set 5,c                 ; G = B
        ld a,c
        ld (pad_k1),a
        ; keys 2
        ld c,0
        ld a,(kr6)
        bit 3,a
        jr nz,$+4
        set 0,c                 ; I up
        ld a,(kr7)
        bit 3,a
        jr nz,$+4
        set 1,c                 ; K down
        bit 5,a
        jr nz,$+4
        set 2,c                 ; J left
        bit 1,a
        jr nz,$+4
        set 3,c                 ; L right
        bit 4,a
        jr nz,$+4
        set 4,c                 ; ; = A
        bit 2,a
        jr nz,$+4
        set 5,c                 ; : = B
        ld a,c
        ld (pad_k2),a
        ; system keys
        ld c,0
        ld a,(kr6)
        bit 2,a
        jr nz,$+4
        set 0,c                 ; RETURN
        ld a,(kr4)
        bit 4,a
        jr nz,$+4
        set 1,c                 ; SPACE
        ld a,(kr0)
        bit 4,a
        jr nz,$+4
        set 2,c                 ; Q
        bit 0,a
        jr nz,$+4
        set 3,c                 ; T
        ld a,(skey)
        cpl
        and c
        ld hl,skey_new
        or (hl)
        ld (hl),a
        ld a,c
        ld (skey),a
        ; ---- players
        ld a,(pad_j1)
        ld hl,pad_k1
        or (hl)
        ld b,a                  ; P1 in 2-player mode
        ld a,(pad_j2)
        ld hl,pad_k2
        or (hl)
        ld c,a                  ; P2 in 2-player mode
        ld a,(two_player)
        or a
        jr nz,.two
        ld a,b
        or c
        ld b,a                  ; one player: every controller drives P1
        ld c,0
.two:   ld a,b
        ld (p1_cur),a
        ld hl,p1_prev
        ld a,(hl)
        cpl
        and b
        ld (hl),b
        ld hl,p1_new
        or (hl)
        ld (hl),a
        ld a,c
        ld (p2_cur),a
        ld hl,p2_prev
        ld a,(hl)
        cpl
        and c
        ld (hl),c
        ld hl,p2_new
        or (hl)
        ld (hl),a
        ; menu input: everything together
        ld a,(pad_j1)
        ld hl,pad_j2
        or (hl)
        ld hl,pad_k1
        or (hl)
        ld hl,pad_k2
        or (hl)
        ld b,a
        ld hl,m_prev
        ld a,(hl)
        cpl
        and b
        ld (hl),b
        ld hl,m_new
        or (hl)
        ld (hl),a
        ; control test extras
        ld a,(ct_on)
        or a
        ret z
        jp ct_field

; joy_trust: C = a joystick's pad, HL = its count -> A = the pad, or 0.
; With no interface fitted the ports read as whatever is on the data bus, often as
; buttons held for ever.  So a stick counts only once it has been seen at rest for
; JOYREST fields running (a third of a second).
joy_trust:
        ld a,(hl)
        cp JOYREST
        ld a,c
        ret nc
        inc (hl)
        or a
        ret z
        xor a
        ld (hl),a
        ret

; take_input: copy one player's latched presses for this tick.
;   HL = p1_new or p2_new -> A = presses (cleared)
take_new:
        di
        ld a,(hl)
        ld (hl),0
        ei
        ret

; menu_keys: A = new menu presses (pad bits), B = new system keys; both cleared
menu_keys:
        di
        ld a,(skey_new)
        ld b,a
        xor a
        ld (skey_new),a
        ld a,(m_new)
        ld c,a
        xor a
        ld (m_new),a
        ld a,c
        ei
        ret

clear_keys:
        di
        xor a
        ld (skey_new),a
        ld (m_new),a
        ld (p1_new),a
        ld (p2_new),a
        ei
        ret

; ---------------------------------------------------------------------------
; FRAME PACING
; frame_end: SB is complete.  Wait until the interrupt has copied it and at
; least tick_len fields have passed since the last frame, playing sound (or
; halting) meanwhile.  Counts slow ticks and, in debug mode, spare time.
; ---------------------------------------------------------------------------
frame_end:
        ld a,1
        ld (frame_ready),a
        ld hl,0
        ld (spare),hl
frame_w:
        call idle_wait
        ld a,(frame_ready)
        or a
        jr nz,frame_w
        ld a,(tick_len)
        ld b,a
        ld a,(fieldcnt)
        cp b
        jr c,frame_w
        jr z,frame_ok
        ld a,(tick_len)
        cp 2
        jr nz,frame_ok
slow_hit:
        ld hl,(slow_ticks)
        inc hl
        ld (slow_ticks),hl
frame_ok:
        xor a
        ld (fieldcnt),a
        ; spare time this tick (debug): keep the smallest over 25 ticks
        ld a,(dbg_on)
        or a
        ret z
        ld hl,(spare)
        ld de,(spare_min)
        or a
        sbc hl,de
        jr nc,frame_nm
        ld hl,(spare)
        ld (spare_min),hl
frame_nm:
        ld hl,dbg_cnt
        inc (hl)
        ld a,(hl)
        cp 25
        ret c
        ld (hl),0
        ld hl,(spare_min)
        ld (spare_show),hl
        ld hl,$FFFF
        ld (spare_min),hl
        ld a,1
        ld (dbg_dirty),a
        ret

; idle_wait: returns after the next interrupt
idle_wait:
        xor a
        ld (irqflag),a
        ld a,(dbg_on)
        or a
        jr nz,.count
        ld a,(sfx_mode)
        or a
        jr z,.h
        push ix
        call main_audio
        pop ix
        ret
.h:     ei
        halt
        ret
.count: ; 35 T per loop: spare T = count * 35
        ld hl,(spare)
.cl:    inc hl
        ld a,(irqflag)
        or a
        jr z,.cl
        ld (spare),hl
        ret

; wait_fields: B fields, with sound
wait_fields:
        push bc
        call idle_wait
        pop bc
        djnz wait_fields
        ret

; ---------------------------------------------------------------------------
; SOUND.  One voice on the 1-bit speaker, square tone or noise, driven by
; step lists: db fields, mode (0 rest, 1 tone, 2 noise), dw pitch step;
; fields = 0 ends.  The voice runs in the idle time between ticks and
; through field sync inside the interrupt.
; ---------------------------------------------------------------------------
; play_sfx: HL = step list (replaces whatever is playing)
play_sfx:
        di
        ld (sfx_ptr),hl
        xor a
        ld (sfx_dur),a
        call sfx_next
        ei
        ret

sfx_tick:
        ld a,(sfx_dur)
        or a
        ret z
        dec a
        ld (sfx_dur),a
        ret nz
sfx_next:
        ld hl,(sfx_ptr)
        ld a,(hl)
        or a
        jr z,.end
        ld (sfx_dur),a
        inc hl
        ld a,(hl)
        ld (sfx_mode),a
        inc hl
        ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld (sfx_step),de
        ld (sfx_ptr),hl
        ret
.end:   xor a
        ld (sfx_mode),a
        ld (sfx_dur),a
        ld a,(sfx_loop)
        or a
        ret z
        ld hl,(sfx_loopp)
        ld (sfx_ptr),hl
        jr sfx_next

; main_audio: play until the interrupt flag is set
main_audio:
        ld a,(latch)
        and $DE
        or $20
        ld ixl,a                ; speaker idle state
        ld de,(sfx_step)
        ld hl,(sfx_acc)
        ld b,rndtab>>8
        ld a,(sfx_mode)
        cp 2
        jr z,.noise
        cp 1
        jr z,.tone
        ei
        halt
        ret
.tone:  ei
.tl:    add hl,de
        ld a,h
        rla
        sbc a,a
        and $21
        xor ixl
        ld (LATCH),a
        ld a,(irqflag)
        or a
        jp z,.tl
        ld (sfx_acc),hl
        ld a,ixl
        ld (LATCH),a
        ret
.noise: ei
.nl:    add hl,de
        ld c,h
        ld a,(bc)
        xor ixl
        ld (LATCH),a
        ld a,(irqflag)
        or a
        jp z,.nl
        ld (sfx_acc),hl
        ld a,ixl
        ld (LATCH),a
        ret

; isr_audio: same voice, until field sync ends (called inside the interrupt)
isr_audio:
        push ix
        ld a,(latch)
        and $DE
        or $20
        ld ixl,a
        ld de,(sfx_step)
        ld hl,(sfx_acc)
        ld b,rndtab>>8
        ld a,(sfx_mode)
        cp 2
        jr z,.noise
.tl:    add hl,de
        ld a,h
        rla
        sbc a,a
        and $21
        xor ixl
        ld (LATCH),a
        ld a,(LATCH)            ; bit 7 = 1 once field sync is over
        rla
        jr nc,.tl
        jr .done
.noise: add hl,de
        ld c,h
        ld a,(bc)
        xor ixl
        ld (LATCH),a
        ld a,(LATCH)
        rla
        jr nc,.noise
.done:  ld (sfx_acc),hl
        ld a,ixl
        ld (LATCH),a
        pop ix
        ret

stop_sfx:
        di
        xor a
        ld (sfx_mode),a
        ld (sfx_dur),a
        ld (sfx_loop),a
        ei
        ret

; random: A = next pseudo-random byte (16-bit LFSR)
random:
        ld hl,(seed)
        ld a,h
        rra
        ld a,l
        rra
        xor h
        ld h,a
        ld a,l
        rra
        ld a,h
        rra
        xor l
        ld l,a
        xor h
        ld h,a
        ld (seed),hl
        ret

; quit to the SD card menu: map the loader's EPROM back and restart
quit_to_sd:
        di
        xor a
        out ($37),a
        jp 0

; ---------------------------------------------------------------------------
; THE SCROLLING STAGE: 192 pixels (48 bytes) wide, rows 10-63.  Rows below
; SKYROWS (the starry sky) never scroll; they always come from camera 32.
; ---------------------------------------------------------------------------
; build_stage2: STAGE2 = STAGE0 shifted left by 2 pixels
build_stage2_i:
        ld hl,STAGE0
        ld bc,STAGE2
        ld a,54
.r:     push af
        ld d,STAGEW-1
.b:     ld a,(hl)
        inc hl
        add a,a
        add a,a
        add a,a
        add a,a
        ld e,a
        ld a,(hl)
        rrca
        rrca
        rrca
        rrca
        and $0F
        or e
        ld (bc),a
        inc bc
        dec d
        jr nz,.b
        ld a,(hl)
        inc hl
        add a,a
        add a,a
        add a,a
        add a,a
        ld (bc),a
        inc bc
        pop af
        dec a
        jr nz,.r
        ret

; stage_src: C = row (10-63), B = camera (even, 0-64) -> HL = first byte
stage_src:
        ld a,c
        sub 10
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        add hl,hl               ; row * 16
        ld d,h
        ld e,l
        add hl,hl
        add hl,de               ; row * 48
        ld a,b
        rrca
        rrca
        and $3F
        ld e,a
        ld d,0
        add hl,de
        ld de,STAGE0
        bit 1,b
        jr z,.s0
        ld de,STAGE2
.s0:    add hl,de
        ret

; stage_rows: A = first row, B = rows, DE = where they go (a 32-byte-wide
; buffer, already at that row).  Rows below SKYROWS use camera 32, the rest
; camera (src_cam).
stage_rows:
        call h0_on
        call stage_rows_i
        jp h0_off
stage_rows_i:
        cp SKYROWS
        jr nc,.scroll
        ; the still rows first (camera 32)
        push af
        push bc
        push de
        ld c,a
        ld b,32
        call stage_src
        pop de
        pop bc
        pop af
.s1:    push bc
        call ldirow
        ld bc,STAGEW-32
        add hl,bc
        pop bc
        inc a
        dec b
        ret z
        cp SKYROWS
        jr c,.s1
.scroll:
        push af
        push bc
        push de
        ld c,a
        ld a,(src_cam)
        ld b,a
        call stage_src
        pop de
        pop bc
        pop af
.s2:    push bc
        call ldirow
        ld bc,STAGEW-32
        add hl,bc
        pop bc
        djnz .s2
        ret

; bg_build: BG = the HUD band and the stage seen from camera (src_cam)
bg_build:
        call h0_on
        call .i
        jp h0_off
.i:     ld hl,BG
        ld de,BG+1
        ld bc,HUDROWS*32-1
        ld (hl),$AA
        ldir
        ld a,10
        ld b,54
        ld de,BG+10*32
        call stage_rows_i
        ld a,(src_cam)
        ld (bg_cam),a
        ret

; anim_step: every ANIMRATE ticks swap the stage's animated bytes to their
; other phase (not while a message has the view frozen) and ask for a redraw
anim_step:
        ld a,(cam_lock)
        or a
        ret nz
        ld hl,anim_t
        inc (hl)
        ld a,(hl)
        cp ANIMRATE
        ret c
        ld (hl),0
        ld a,(anim_ph)
        xor 1
        ld (anim_ph),a
        ld c,a
        call h0_on
        ld hl,PATCH
        ld b,(hl)
        inc hl
        ld a,b
        or a
        jr z,.done
.l:     ld e,(hl)
        inc hl
        ld d,(hl)
        inc hl
        ld a,c
        or a
        ld a,(hl)
        jr z,.a
        inc hl
        ld a,(hl)
        dec hl
.a:     ld (de),a
        inc hl
        inc hl
        djnz .l
        ld a,1
        ld (scrolled),a
.done:  jp h0_off
