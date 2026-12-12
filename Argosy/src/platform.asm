; =====================================================================
;  platform.asm - VZ300 hardware services, in fixed RAM (visible with
;  either mapper setting).
;
;  Display: the game draws into one of two pages in the low window
;  ($4000, $4800).  present hands the finished page to the field
;  interrupt, which copies it straight to the VDG in the top border:
;  43 rows (the view) in one field, so no tearing and no snow.  The 21
;  rows below (the cockpit, or captions) have a single buffer at LOWBUF
;  and are copied in a field of their own, only when they change.
;
;  Interrupts: the field-sync line stays low for 56 scan lines.  When a
;  field has little to do the handler returns with interrupts still off
;  (irq_armed = 0) rather than burning that time, and poll turns them
;  on again once the line is high.
; =====================================================================
LOWBUF          equ FRAME_A+43*32
VRAM            equ $7000
IRQ_STACK       equ $6000               ; down to $5F63
SPK             equ $21                 ; both speaker lines, push-pull
MUS_BURST       equ 72                  ; scan lines of sound in a field
SFX_BURST       equ 58                  ; that has nothing to copy
MENU_BURST      equ 220                 ; the same, in an idle menu
SPLIT_LINES     equ 136

; Compose whatever needs composing (menus, charts, captions), then come
; back.  Called by every wait.  Keeps all registers.
refresh_display:
        push af
        push bc
        push de
        push hl
        push ix
        push iy
        call map_display
        call paint_screen
        call map_game
        pop iy
        pop ix
        pop hl
        pop de
        pop bc
        pop af
        ret

map_display:
        ld a,3
        jr select_map
map_game:
        ld a,7
; The handler restores live_map, so a field landing between these two
; instructions is harmless: no need to hold interrupts off.
select_map:
        ld (live_map),a
        out ($37),a
        ret

fetch_name:
        push af
        push bc
        call map_display
        ld de,name_buf
        ld bc,10
        ldir
        call map_game
        ld hl,name_buf
        pop bc
        pop af
        ret

; run the tunnel effect A (bank 0)
run_warp:
        push af                         ; (its tables go where the last picture of
        call wait_page                  ; space may still be waiting)
        pop af
        ld c,a
        ld a,255                        ; (no page is composed meanwhile)
        ld (display_kind),a
        call map_display
        ld a,c
        call warp
        call wait_page
        jp map_game
; wait until A fields after the last wait, the speaker playing
field_wait:
        ld b,a
        ld a,(lastframe)
        ld c,a
.l:     call poll
        ld a,(fieldcnt)
        sub c
        cp b
        jr nc,.e
        call speaker_slice
        jr .l
.e:     ld a,(fieldcnt)
        ld (lastframe),a
        ret

; BC bytes from bank 0 at HL to DE
fetch_block:
        call map_display
        ldir
        jp map_game

; HL = a copy (ui_buf) of the A'th 0-terminated string of a list in bank 0.
; Keeps BC, DE.
nth_str:
        push bc
        push de
        ld b,a
        inc b
        call map_display
        jr .in
.l:     ld a,(hl)
        inc hl
        or a
        jr nz,.l
.in:    djnz .l
        ld de,ui_buf
.c:     ld a,(hl)
        ld (de),a
        inc hl
        inc de
        or a
        jr nz,.c
        call map_game
        ld hl,ui_buf
        pop de
        pop bc
        ret

; B rows of C blocks from bank 0 at HL to MENU_CELLS address DE
raw_block:
        call map_display
.r:     push bc
        push de
.c:     ld a,(hl)
        inc hl
        ld (de),a
        set 3,d
        ld a,RAW
        ld (de),a
        res 3,d
        inc de
        dec c
        jr nz,.c
        pop de
        ex de,hl
        ld bc,40
        add hl,bc
        ex de,hl
        pop bc
        djnz .r
        jp map_game

; wait until the last page handed over has gone to the VDG
wait_page:
        call poll
        ld a,(up_main)
        or a
        ret z
        call speaker_slice
        jr wait_page
wait_split:
        call poll
        ld a,(sp_left)
        or a
        ret z
        call speaker_slice
        jr wait_split
wait_low:
        call poll
        ld a,(up_low)
        or a
        ret z
        call speaker_slice
        jr wait_low

; A = high byte of a finished page: add its captions and queue it
submit_page:
        push af
        call wait_page
        call map_display
        pop af
        ld (cpage),a
        call captions
        call map_game
        ld a,(cpage)
        ld (up_src),a
        xor a
        ld (up_split),a
        ld hl,pal_flash                 ; the other palette: for a page or
        ld a,(hl)                       ; two, or (255) until further notice
        or a
        ld a,8
        jr z,.pal
        bit 7,(hl)
        jr nz,$+3
        dec (hl)
        ld a,$18
.pal:   ld (up_latch),a
        ld a,43
        ld (up_main),a                  ; (last: the handler may run now)
        ret

; the message line, on the page already showing (the game is paused)
show_message:
        ld a,(draw_bank)
        xor 8
        jr submit_page

; Interrupts back on after a field the handler left early.  Call it at
; least once in any 50,000 T.  Keeps all registers.
poll:   push af
        ld a,(irq_armed)
        or a
        jr nz,.on
        ld a,($68ff)
        rla                             ; field sync over?
        jr nc,.on
        ld a,1
        ld (irq_armed),a
        ei
.on:    pop af
        ret

init_clock:
        ld a,7
        ld (live_map),a
        ld (irq_armed),a
        ld hl,$5e00
        ld de,$5e01
        ld bc,256
        ld (hl),$5f
        ldir
        ld a,$c3
        ld ($5f5f),a
        ld hl,field_irq
        ld ($5f60),hl
        ld a,$5e
        ld i,a
        im 2
        ei
        ret

; ---------------------------------------------------------------------
; the field interrupt.  It moves to its own stack at once: clear_page
; points SP into the page it is clearing.
; ---------------------------------------------------------------------
field_irq:
        ld (irq_sp),sp
        ld sp,IRQ_STACK
        push af
        ld a,(irq_armed)                ; a stray EI inside the same field
        or a
        jp z,.stray
        push bc
        push de
        push hl
        ld hl,fieldcnt
        inc (hl)
        ld hl,(field_phase)             ; anchor the oscillator to elapsed
        ld de,(audio_adv)               ; time: 312 samples a field
        add hl,de
        ld (field_phase),hl
        ld (audio_phase),hl
        ld a,(up_main)
        or a
        jr nz,.main
        ld a,(split_active)
        or a
        jp nz,split_field
        ld a,(up_low)
        or a
        jr nz,.low
        ; nothing to copy: the tracker, then a burst of sound
        call sound_tick
        ld de,(audio_step)
        ld a,d
        or e
        jr z,.leave                     ; silent
        ld a,(vz_latch)
        or $20
        ld c,a
        ld a,(trk_on)
        or a
        ld b,SFX_BURST
        jr z,.burst
        ld b,MUS_BURST
        ld a,(idle)                     ; a menu doing nothing: hold the
        or a                            ; note for most of the field
        jr z,.burst
        ld b,MENU_BURST
.burst: ld a,(nz_on)
        or a
        jr nz,.hiss
        call tone_block
        jr .leave
.hiss:  call noise_block
        jr .leave

.low:   xor a
        ld (up_low),a
        ld a,(vz_latch)
        ld c,a
        ld b,21
        exx
        push bc
        push de
        push hl
        ld hl,LOWBUF
        ld de,VRAM+43*32
        exx
        call copy_rows
        jr .copied
.main:  ld b,a                          ; rows to copy
        xor a
        ld (up_main),a
        ld a,(up_split)
        ld (split_active),a
        ld a,(up_latch)
        ld (vz_latch),a
        ld c,a
        ld a,(up_src)
        exx
        push bc
        push de
        push hl
        ld h,a
        ld l,0
        ld de,VRAM
        exx
        call copy_rows
.copied:exx
        pop hl
        pop de
        pop bc
        exx
        call sound_tick                 ; (the speaker stays as it is)
.leave: pop hl
        pop de
        pop bc
        ld a,($68ff)                    ; sync over: back as usual
        rla
        jr nc,.early
        pop af
        ld sp,(irq_sp)
        ei
        ret
.early: xor a                           ; still low: poll re-enables us
        ld (irq_armed),a
.stray: pop af
        ld sp,(irq_sp)
        ret

; the tracker and effects, 50 times a second (the tunes are in bank 0)
sound_tick:
        ld a,3
        out ($37),a
        call snd_tick
        call snd_half
        ld a,(live_map)
        out ($37),a
        ret

; B rows of 32 bytes from HL' to DE', one oscillator sample a row (580 T).
; C = VDG latch.
copy_rows:
        ld a,c
        or $20
        ld c,a
        ld hl,(audio_phase)
        ld de,(audio_step32)
.row:   add hl,de
        ld a,h
        rlca
        sbc a,a
        and SPK
        xor c
        ld ($6800),a
        exx
        rept 32
        ldi
        endr
        exx
        djnz .row
        ld (audio_phase),hl
        ret

; ---------------------------------------------------------------------
; charts and system data: 36 bitmap rows over seven text rows.  The
; latch is switched 108 lines into the picture, timed from the end of
; field sync (sync_end), with a sample every scan line.  A new page goes over in
; 256-byte blocks (32 lines each), two a field.
; ---------------------------------------------------------------------
split_field:
        exx
        push bc
        push de
        push hl
        exx
        call sound_tick
        xor a
        ld (vz_latch),a                 ; foreground sound runs in the text
        ld c,$28
        ld a,(sp_left)
        or a
        jr z,.tone1
        call split_block
        jr .sync2
.tone1: ld b,32
        call tone_block
.sync2: call sync_end
        rept 30                         ; (the latch, 170 lines on: see sync_end)
        nop
        endr
        ld a,(sp_left)                  ; both ways take the same time
        or a
        jr z,.tone2
        ld a,(sp_left)                  ; (13 T, to match)
        call split_block
        jr .rest
.tone2: nop
        nop
        nop
        call tone_32
.rest:  ld b,SPLIT_LINES
        call tone_block
        ld a,$20
        ld ($6800),a
        ld c,$20                        ; the text band
        ld b,45
        call tone_block
        exx
        pop hl
        pop de
        pop bc
        exx
        jp field_irq.leave

; Wait for the end of field sync, a look every 12 T: the caller goes on 0 to
; 11 T after the sync would allow.  That matters for the split.  The VDG steps
; to its next row at a moment in the blanking, and a mode change before it
; shows the old row again, 11 lines of it, with the text pushed down.  On a
; real VZ300 that moment was inside the 17 T the split used to wander over.
; So: write the latch later, between there and the left edge of the picture
; (T 35 to 46 of the line in VZonPC), and wander less.
sync_end:
        ld hl,$68ff
        xor a
.look:  rept 64
        or (hl)                         ; 7
        ret m                           ; 5, or 11
        endr
        or (hl)
        jp p,.look                      ; (one look in 65 takes 17 T)
        ret

; one 256-byte block of the new page, eight bytes a line
split_block:
        nop                             ; (to match tone_32)
        nop
        nop
        ld hl,sp_left
        dec (hl)
        ld hl,(sp_src)                  ; L = block number, H = page
        ld a,l
        add a,h
        ex af,af'
        ld a,l
        inc a
        ld (sp_src),a
        dec a
        exx
        add a,high VRAM
        ld d,a
        ld e,0
        ex af,af'
        ld h,a
        ld l,e
        exx
        ld b,32
        ld hl,(audio_phase)
        ld de,(audio_step)
.l:     add hl,de
        ld a,h
        rlca
        sbc a,a
        and SPK
        xor c
        ld ($6800),a
        exx
        rept 8
        ldi
        endr
        exx
        rept 8
        nop
        endr
        djnz .l
        ld (audio_phase),hl
        ret
; B samples of white noise, 228 T each, C = the latch: a shift register
; that moves on once every (nz_on) samples - the fewer, the sharper the hiss
noise_block:
        ld hl,(nz_reg)
        ld a,(nz_on)
        ld d,a
        ld e,a
.l:     dec e
        jr nz,.hold
        ld e,d
        add hl,hl
        jr nc,.hold
        ld a,l
        xor $2d
        ld l,a
.hold:  ld a,h
        rlca
        sbc a,a
        and SPK
        xor c
        ld ($6800),a
        rept 38
        nop
        endr
        djnz .l
        ld (nz_reg),hl
        ret

; 32 lines of tone, as long as split_block
tone_32:
        rept 33
        nop
        endr
        ld b,32

; One 16-bit phase-accumulator sample per 228 VZ T-states. C holds
; the video mode, leaving the oscillator independent of the raster latch.
tone_block:
        ld hl,(audio_phase)
        ld de,(audio_step)
.loop:  add hl,de
        ld a,h
        rlca
        sbc a,a
        and SPK
        xor c
        ld ($6800),a
        rept 42
        nop
        endr
        djnz .loop
        ld (audio_phase),hl
        ret

wait_frame:
        ld a,FRAMEF
        jr wait_fields
wait_field:
        ld a,1
wait_fields:
        push af
        call refresh_display
        pop af
        ld b,a
        ld a,(display_kind)
        or a
        ld a,0
        jr nz,$+3
        inc a
        ld (idle),a
        ld a,b
        call field_wait
        xor a
        ld (idle),a
        ret

 ; Foreground samples use the same 228-T cadence as the field driver.
; Commit each phase advance atomically so a field IRQ can continue from
; it. The interruptible tail leaves the PAL sync edge available.
speaker_slice:
        ld de,(audio_step)
        ld a,d
        or e
        ret z
        ld a,(irq_armed)                ; (its EI must not come too soon)
        or a
        ret z
        push bc
        ld a,(nz_on)
        or a
        jr nz,.hiss
        ld b,32
.sample:di
        ld hl,(audio_phase)
        add hl,de
        ld (audio_phase),hl
        ld a,h
        rlca
        sbc a,a
        and SPK
        ld hl,vz_latch                  ; (a field may change it)
        xor (hl)
        xor $20
        ld ($6800),a
        ei
        rept 29
        nop
        endr
        djnz .sample
        pop bc
        ret
.hiss:  ld a,(vz_latch)
        or $20
        ld c,a
        ld b,8
        push hl
        call noise_block
        ld a,(vz_latch)                 ; a field may have changed it under us
        or $20
        cp c
        jr z,.same
        ld ($6800),a
.same:  pop hl
        pop bc
        ret

; Single-key matrix test. All masks are active low on the hardware.
        macro sample addr,bitno,dest,flag
        ld a,(addr)
        bit bitno,a
        jr nz,$+4
        set flag,dest
        endm
vz_flight:
        ld c,0
        ld e,0
        sample $68ef,0,c,0  ; N
        sample $68ef,5,c,1  ; M
        sample $68fd,1,c,2  ; S
        sample $68fb,1,c,3  ; X
        sample $68fd,4,c,4  ; A
        sample $68ef,4,c,5
        sample $68fb,2,c,6
        sample $68fd,2,e,0
        sample $68fb,3,e,2
        sample $68fd,5,e,3
        sample $68fe,3,e,6
        ld a,($687f)
        cpl
        ld b,a
        and 1
        ld (hkey),a
        ld a,b
        and 32
        ld (jkey),a
        call joy_read
        or c
        ld c,a
        ld a,(joy_sw2)
        or e
        ld (mkey),a
        ld a,c
        ret

read_keys:
        push bc
        push de
        ld c,0
        sample $68ef,0,c,0
        sample $68ef,5,c,1
        sample $68fd,1,c,2
        sample $68fb,1,c,3
        sample $68ef,4,c,4
        sample $68bf,2,c,4
        call joy_read
        or c
        pop de
        pop bc
        ret

; Translate only the original command rows still used by the game.
key_row:
        push bc
        ld c,0
        cp 3
        jr nz,.digits
        sample $68bf,3,c,7
        sample $68bf,1,c,1
        sample $68bf,4,c,0
        jr .done
.digits: cp 5
        jr nz,.special
        sample $68f7,4,c,7
        sample $68f7,1,c,6
        sample $68f7,3,c,5
        sample $68f7,5,c,4
        sample $68f7,0,c,3
        jr .done
.special: cp 9
        jr nz,.ctrl
        sample $68fb,5,c,7 ; V = help
        jr .done
.ctrl:  cp 8
        jr nz,.qs
        sample $68fd,2,c,6
        jr .done
.qs:    cp 2
        jr nz,.space
        sample $68fe,4,c,7
        sample $68fd,1,c,5
        jr .done
.space: sample $68ef,4,c,4
.done:  ld a,c
        cpl
        pop bc
        ret

getkey:
        push bc
        push de
        push hl
        ld hl,key_names
        ld d,$fe
.row:   ld b,6
        ld a,d
        ld (.scan+1),a
.scan:  ld a,($68fe)
.bit:   rra
        jr nc,.hit
        inc hl
        djnz .bit
        rlc d
        jr c,.rowcheck
        jr .end
.rowcheck:
        jr .row
.hit:   ld a,(hl)
        jr .out
.end:   xor a
.out:   pop hl
        pop de
        pop bc
        ret
key_names:
        db "TW",0,"EQR","GS",0,"DAF","BX",0,"CZV","52",0,"314"
        db "N.",0,", M","69-807","YO",13,"IPU","HL:K;J"
anykey:
        ld a,($6800)
        cpl
        and 63
        ret nz
        call joy_read
        or a
        ret

