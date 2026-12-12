; =====================================================================
;  sys.asm - field sync, the speaker, keyboard, joystick, random numbers
;
;  Interrupts stay off.  Field sync (LATCH bit 7 low) starts every 20 ms
;  and lasts 56 scan lines; the picture starts 118 lines after it begins.
;  A CPU access to video RAM while the picture is drawn shows as snow, so
;  everything is drawn in SCREEN (BennVenn RAM), and blit copies all of it
;  to video RAM in the 26900 T-states between the start of field sync and
;  the first picture line.
;
;  The speaker has no tone generator: the wait loops run a 16-bit
;  oscillator (81 T-states a sample) and drive the speaker from it.
; =====================================================================

; ---------------------------------------------------------------------
; poll: call at least every ~12000 T while working.  Counts a field (and
; runs the sound tick) when field sync has started since the last look.
; Keeps every register except AF.
; ---------------------------------------------------------------------
poll:
        ld a,(LATCH)
        and 80h
pollcmp:
        cp 80h                      ; the level seen last (self-modified)
        ret z
        ld (pollcmp+1),a
        or a
        ret nz                      ; sync ended: nothing to do
field_start:
        push bc
        push de
        push hl
        ld hl,fieldcnt
        inc (hl)
        call snd_tick
        pop hl
        pop de
        pop bc
        ret

; ---------------------------------------------------------------------
; wait_edge: wait for the next field sync to start (a fresh edge, not one
; already under way), playing the sound meanwhile.  Counts the field and
; runs the sound tick.  Keeps BC, DE, HL, IX, IY.
; ---------------------------------------------------------------------
wait_edge:
        call edge_raw
; the sound tick, keeping BC, DE, HL
tick_now:
        push bc
        push de
        push hl
        call snd_tick
        pop hl
        pop de
        pop bc
        ret

; edge_raw: the same, without the sound tick (the caller runs it)
edge_raw:
        call poll                   ; count an edge that went by unseen
        push bc
        push de
        push hl
        push ix
        ld hl,snd_heard             ; a wait that starts during sync lasts
        inc (hl)                    ; nearly a field: that counts as two
        ld a,(LATCH)
        rla
        jr c,$+3
        inc (hl)
        ld hl,(nz_ptr)              ; keep the noise source in the program
        ld a,h
        cp high end_of_program
        jr c,.nzok
        ld hl,start
.nzok:  push hl
        pop ix
        ld hl,(snd_phase)
        ld de,(snd_step)
        ld a,(mode)
        ld c,a
        ld a,(snd_mode)
        dec a
        jr z,.t1
        dec a
        jr z,.n1
        ld a,c                      ; silent
        ld (LATCH),a
.s1:    ld a,(LATCH)
        rla
        jr nc,.s1                   ; while in sync
.s2:    ld a,(LATCH)
        rla
        jr c,.s2                    ; until sync starts
        jr .edge
; tone: 81 T a sample on both paths
.t1:    ld a,(LATCH)                ; 13
        rla                         ; 4
        jr c,.t2                    ; 7
        add hl,de                   ; 11
        ld a,h                      ; 4
        rlca                        ; 4
        sbc a,a                     ; 4
        and SPK                     ; 7
        xor c                       ; 4
        ld (LATCH),a                ; 13
        jp .t1                      ; 10
.t2:    ld a,(LATCH)
        rla
        jr nc,.edge
        add hl,de
        ld a,h
        rlca
        sbc a,a
        and SPK
        xor c
        ld (LATCH),a
        jp .t2
; noise: a new random level each time the oscillator wraps
.n1:    ld a,(LATCH)
        rla
        jr c,.n2
        add hl,de
        jr nc,.n1
        ld a,(ix+0)
        inc ix
        rlca
        sbc a,a
        and SPK
        xor c
        ld (LATCH),a
        jr .n1
.n2:    ld a,(LATCH)
        rla
        jr nc,.edge
        add hl,de
        jr nc,.n2
        ld a,(ix+0)
        inc ix
        rlca
        sbc a,a
        and SPK
        xor c
        ld (LATCH),a
        jr .n2
.edge:  ld (snd_phase),hl
        ld (nz_ptr),ix
        xor a
        ld (pollcmp+1),a            ; (sync is low now)
        ld hl,fieldcnt
        inc (hl)
        pop ix
        pop hl
        pop de
        pop bc
        ret

; wait for the start of the next game frame: the first fresh field-sync
; edge at least FRAMEF fields after the last frame.  Keeps BC, DE.
; The picture is copied to video RAM straight away.  Keeps BC, DE.
wait_frame:
        push bc
        push de
.w:     call edge_raw
        ld a,(lastframe)
        ld b,a
        ld a,(fieldcnt)
        sub b
        cp FRAMEF
        jr nc,.due
        call tick_now
        jr .w
.due:   jr z,.ok
        ld hl,drops                 ; ran late
        inc (hl)
.ok:    ld a,(fieldcnt)
        ld (lastframe),a
        call blit
        call tick_now
        pop de
        pop bc
        ret

; wait A fields, showing SCREEN at each
wait_fields:
        push bc
        ld b,a
.f:     call wait_field
        djnz .f
        pop bc
        ret

; wait for the next field and show SCREEN (in the front end's pages only
; the rows marked in DIRTY, so the music gets the time).  Keeps BC, DE, HL.
wait_field:
        call edge_raw
        push bc
        push de
        push hl
        ld a,(pblit)
        or a
        jr nz,.part
        call blit
        jr .done
.part:  call blit_dirty
.done:  pop hl
        pop de
        pop bc
        jp tick_now

; ---------------------------------------------------------------------
; blit: SCREEN to video RAM, 16 bytes at a time through the registers
; (204 T-states each, 26112 in all), then the mode latch.  Call it
; straight after a field-sync edge.  Keeps IX; uses AF, BC, DE, HL and
; the alternate set.
; ---------------------------------------------------------------------
blit:
        push ix
        ld (blit_sp),sp
        ld a,MAP1                   ; the canvases
        out (37h),a
        jp BLITCODE

; write the unrolled blit to BLITCODE: for each 16 bytes
;   ld sp,src : pop af,bc,de,hl : exx : pop bc,de,hl,ix
;   ld sp,dst+16 : push ix : push hl,de,bc : exx : push hl,de,bc,af
gen_blit:
        ld hl,BLITCODE
        ld de,SCREEN                ; source
        ld b,128
.c:     ld (hl),31h                 ; ld sp,src
        inc hl
        ld (hl),e
        inc hl
        ld (hl),d
        inc hl
        push de
        push bc
        ld de,blit_pop
        ex de,hl
        ld bc,10
        ldir
        ex de,hl
        pop bc
        pop de
        ld (hl),31h                 ; ld sp,dst + 16
        inc hl
        ld a,e
        add a,16
        ld (hl),a
        inc hl
        ld a,d
        adc a,high (VRAM-SCREEN)
        ld (hl),a
        inc hl
        push de
        push bc
        ld de,blit_push
        ex de,hl
        ld bc,10
        ldir
        ex de,hl
        pop bc
        pop de
        ld a,e
        add a,16
        ld e,a
        jr nc,$+3
        inc d
        djnz .c
        ex de,hl
        ld hl,blit_tail
        ld bc,blit_tail_end-blit_tail
        ldir
        ret

blit_pop:
        pop af
        pop bc
        pop de
        pop hl
        exx
        pop bc
        pop de
        pop hl
        pop ix
blit_push:
        push ix
        push hl
        push de
        push bc
        exx
        push hl
        push de
        push bc
        push af
blit_tail:
        ld sp,(blit_sp)
        ld a,MAP0
        out (37h),a
        pop ix
        ld a,(mode)
        ld (LATCH),a
        ret
blit_tail_end:
blit_sp:        dw 0
BLIT_TAIL       equ BLITCODE+128*26

; HL = the address of blit chunk A (16 bytes: chunk 2r and 2r+1 are pixel
; row r).  Uses BC, DE.
chunk_addr:
        ld l,a
        ld h,0
        add hl,hl
        ld d,h
        ld e,l                      ; 2a
        add hl,hl
        add hl,hl
        ld b,h
        ld c,l                      ; 8a
        add hl,hl
        add hl,bc
        add hl,de                   ; 26a
        ld bc,BLITCODE
        add hl,bc
        ret

; blit pixel rows B to C only: enter the unrolled code at row B's chunk,
; and leave it after row C through a JP put over the next chunk's start
blit_range:
        push bc
        ld hl,0
        ld (bpatch_at),hl
        ld a,c
        inc a
        cp 64
        jr nc,.go
        add a,a
        call chunk_addr
        ld (bpatch_at),hl
        ld de,bpatch_save
        ld a,(hl)
        ld (de),a
        ld (hl),0C3h                ; jp BLIT_TAIL
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        ld (hl),low BLIT_TAIL
        inc hl
        inc de
        ld a,(hl)
        ld (de),a
        ld (hl),high BLIT_TAIL
.go:    pop bc
        ld a,b
        add a,a
        call chunk_addr
        call .run
        ld hl,(bpatch_at)
        ld a,h
        or l
        ret z
        ex de,hl
        ld hl,bpatch_save
        ldi
        ldi
        ldi
        ret
.run:   push ix
        ld (blit_sp),sp
        ld a,MAP1
        out (37h),a
        jp (hl)

; blit the row ranges listed in DIRTY, and empty the list.  DIRTY: a
; count (0FFh: too many - blit everything), then (first, last) pairs.
DIRTYN          equ 12
blit_dirty:
        ld a,(DIRTY)
        or a
        ret z
        inc a
        jr nz,.list
        ld (DIRTY),a
        jp blit
.list:  dec a
        ld hl,DIRTY+1
.r:     push af
        ld b,(hl)
        inc hl
        ld c,(hl)
        inc hl
        push hl
        call blit_range
        pop hl
        pop af
        dec a
        jr nz,.r
        ld (DIRTY),a
        ret

; add C pixel rows from row B to the DIRTY list (unless they are the same
; as the last ones).  Keeps BC, DE.
mark_rows:
        push bc
        ld a,b
        add a,c
        dec a
        ld c,a                      ; last row
        ld a,(DIRTY)
        cp DIRTYN
        jr nc,.full
        ld h,high DIRTY
        or a
        jr z,.first
        add a,a
        add a,low (DIRTY+1)-2       ; the last pair
        ld l,a
        ld a,(hl)
        cp b
        jr nz,.next
        inc l
        ld a,(hl)
        cp c
        jr z,.same
        dec l
.next:  inc l
        inc l
        jr .put
.first: ld l,low (DIRTY+1)
.put:   ld (hl),b
        inc l
        ld (hl),c
        ld hl,DIRTY
        inc (hl)
.same:  pop bc
        ret
.full:  ld a,0FFh
        ld (DIRTY),a
        pop bc
        ret

; everything (the next partial blit copies all of SCREEN)
mark_all:
        ld a,0FFh
        ld (DIRTY),a
        ret

; mark the 5 rows of a character or tile at screen address DE.  Keeps
; AF, BC, DE, HL.
mark_de5:
        push af
        push bc
        push hl
        ld a,d
        sub high SCREEN
        cp 8
        jr nc,.x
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
        ld b,a                      ; the row
        ld c,5
        add a,c
        cp 65
        jr c,.ok
        ld a,64
        sub b
        ld c,a
.ok:    call mark_rows
.x:     pop hl
        pop bc
        pop af
        ret

; point the blit's view rows (9-63) at HL, DE bytes a row: the flat
; screen (SCREEN rows, 32) or a canvas (65).  A canvas is a ring: after
; lay_wrap rows (0FFh: never) the rows start again at lay_w2.
blit_layout:
        ex de,hl
        ld bc,-16
        add hl,bc
        ex de,hl                    ; DE = stride - 16
        ld bc,16
        push hl
        call .rows
        pop hl
        ld a,(lay_wrap)
        cp 64-VIEWTOP
        ret nc
        ld l,a                      ; again from the row that wraps
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl                   ; * 8 bytes
        push de
        ld de,.rows
        add hl,de
        pop de
        push hl
        ld hl,(lay_w2)
        ret                         ; (into the rows)
.rows:  REPT 64-VIEWTOP            ; (row ($ - .rows) / 8)
        ld (BLITCODE+26*2*(VIEWTOP+($-.rows)/8)+1),hl
        add hl,bc
        ld (BLITCODE+26*(2*(VIEWTOP+($-.rows-4)/8)+1)+1),hl
        add hl,de
        ENDR
.rows_end:
        ASSERT .rows_end-.rows == 8*(64-VIEWTOP)
        ret

; the plain screen: front-end pages, status, text
blit_flat:
        ld a,(lay_ox)
        cp 0FFh
        ret z
        ld a,0FFh
        ld (lay_ox),a
        ld (lay_wrap),a
        ld hl,SCREEN+VIEWTOP*32
        ld de,32
        jp blit_layout
blit_end        equ BLITCODE+128*26+blit_tail_end-blit_tail

; ---------------------------------------------------------------------
; keyboard: rows on address lines A0-A7 of 68xxh, keys active low in
; bits 0-5.  The cursor keys are CTRL with M , . and SPACE; BREAK is
; CTRL and -.
; ---------------------------------------------------------------------
; read_keys: A = K_ bits of the game controls (Q A O P, the cursor keys
; or joystick 1).  Also sets key_pause (RETURN), key_quit (BREAK) and
; key_extra: bit 0 SPACE, 1 R, 4 Y, 5 N.
read_keys:
        push bc
        push de
        push hl
        ld c,0                      ; K_ bits
        ld e,0                      ; extras
        ld a,(68FDh)                ; row 1: A (4), CTRL (2)
        cpl
        ld d,a
        bit 4,a
        jr z,$+4
        set B_DOWN,c
        ld a,(68FEh)                ; row 0: T (0), Q (4), R (5)
        cpl
        bit 0,a
        jr z,$+4
        set 2,e
        bit 4,a
        jr z,$+4
        set B_UP,c
        bit 5,a
        jr z,$+4
        set 1,e
        ld a,(68BFh)                ; row 6: Y (0), O (1), RETURN (2), P (4)
        cpl
        bit 1,a
        jr z,$+4
        set B_LEFT,c
        bit 4,a
        jr z,$+4
        set B_RIGHT,c
        bit 0,a
        jr z,$+4
        set 4,e
        and 4
        ld (key_pause),a
        ld a,(68EFh)                ; row 4: N (0) . (1) , (3) SPACE (4) M (5)
        cpl
        ld b,a
        bit 0,a
        jr z,$+4
        set 5,e
        bit 2,d                     ; CTRL held: the cursor keys
        jr nz,.ctrl
        bit 4,b
        jr z,$+4
        set 0,e
        xor a
        jr .q
.ctrl:  bit 5,b
        jr z,$+4
        set B_LEFT,c
        bit 3,b
        jr z,$+4
        set B_RIGHT,c
        bit 1,b
        jr z,$+4
        set B_UP,c
        bit 4,b
        jr z,$+4
        set B_DOWN,c
        ld a,(68DFh)                ; row 5: - (2)
        cpl
        and 4
.q:     ld (key_quit),a
        ld a,e
        ld (key_extra),a
        call joy_read
        or c
        pop hl
        pop de
        pop bc
        ret

; both joysticks: A = their K_ bits.  On a real VZ a stick's own port (2Eh,
; 2Bh) misses a plain up or down, and sees them only along with left or
; right: the directions are on 2Ch, and 29h and 23h for joystick 2 (and
; 20h, every line of both sticks at once, to be sure of it).  Those
; ports see fire buttons too, so each button is read on its own port.
; All four directions at once = no interface.  Keeps BC, DE, HL.
joy_read:
        push bc
        in a,(JOY1DIR)
        ld b,a
        in a,(JOY2DIR)
        and b
        ld b,a
        in a,(JOY2DIRB)
        and b
        ld b,a
        in a,(JOYALL)
        and b
        or 0F0h
        ld b,a                      ; the directions
        in a,(JOY1FIRE)
        ld c,a
        in a,(JOY1ARM)
        and c
        ld c,a
        in a,(JOY2FIRE)
        and c
        ld c,a
        in a,(JOY2ARM)
        and c
        or 0EFh                     ; the buttons
        and b
        cpl                         ; (bits 5-7 are 0 now)
        ld b,a
        and 0Fh
        cp 0Fh
        ld a,b
        pop bc
        ret nz
        xor a
        ret

; any key down? NZ if so
anykey:
        ld a,(LATCH)
        cpl
        and 3Fh
        ret

; wait until no key is held
wait_release:
.w:     call wait_field             ; (the picture keeps up meanwhile)
        call anykey
        jr nz,.w
        call joy_read
        and K_FIRE
        jr nz,.w
        ret

; keys already held don't count as presses for fe_keys
fe_reset:
        call read_keys
        ld (fe_prev),a
        ld a,14
        ld (fe_rep),a
        ret

; front-end input with auto-repeat: returns A = newly pressed K_ bits
; (held directions repeat every 5 fields after a 14-field delay)
fe_keys:
        call read_keys
        ld c,a
        ld a,(fe_prev)
        cpl
        and c                       ; newly pressed
        ld b,a
        ld a,c
        ld (fe_prev),a
        ld a,b
        or a
        jr z,.rep
        ld a,14
        ld (fe_rep),a
        ld a,b
        ret
.rep:   ld a,c
        and K_DIRS
        ret z
        ld hl,fe_rep
        dec (hl)
        jr z,.fire
        xor a
        ret
.fire:  ld (hl),5
        ld a,c
        and K_DIRS
        ret

; ---------------------------------------------------------------------
; random numbers: HL = xorshift16, A = L
; ---------------------------------------------------------------------
rand:
        push de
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
        ld a,r
        xor l
        ld l,a
        pop de
        ret

; ---------------------------------------------------------------------
; BCD score
; ---------------------------------------------------------------------
; add_score: DE = BCD points (D = high byte: thousands/hundreds, E = tens/ones)
add_score:
        ld hl,score
        ld a,(hl)
        add a,e
        daa
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,d
        daa
        ld (hl),a
        inc hl
        ld a,(hl)
        adc a,0
        daa
        ld (hl),a
        ld a,1
        ld (hud_dirty),a
        ret

; back to the SD card's menu: the BennVenn BIOS reloads VZDOS
exit_to_menu:
        di
        xor a
        ld (LATCH),a
        out (37h),a
        jp 0
