wait_release:
.w:     call wait_field
        call anykey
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

; A = random 0..B-1 (B > 0)
rand_below:
        push bc
        push de
        push hl
        call rand
        ld c,a
        ld e,b
        ld d,0
        ld hl,0
        ld b,8
.m:     add hl,hl
        sla c
        jr nc,.n
        add hl,de
.n:     djnz .m
        ld a,h
        pop hl
        pop de
        pop bc
        ret

; ---------------------------------------------------------------------
; screen helpers (front end): MENU_CELLS written directly
; ---------------------------------------------------------------------
; cls: chars = 0, attrs = A
cls:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
        push af
        xor a
        ld (display_kind),a
        ld (page_ready),a
        ld (pal_flash),a
        ld (up_main),a              ; (whatever was queued is old)
        ld (up_low),a
        ld (sp_left),a
        pop af
        push af
        ld hl,MENU_CELLS
        ld de,MENU_CELLS+1
        ld (hl),0
        ld bc,999
        ldir
        call poll
        pop af
        ld hl,MENU_STYLES
        ld de,MENU_STYLES+1
        ld (hl),a
        ld bc,999
        ldir
        call poll
        call view_reset             ; the play view must redraw everything
        ld a,(split_active)         ; a chart was up: its timed interrupt
        or a                        ; takes most of the CPU, so put a blank
        ret z                       ; page over it at once
        xor a
        ld (up_split),a
        ld a,high FRAME_A
        ld (up_src),a
        ld a,8
        ld (up_latch),a
        ld a,43
        ld (up_low),a
        ld (up_main),a
        ret

; fill a row range with attr A and blank chars: B = first row, C = count
clear_rows:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
        push af
        ld a,b
        call row_addr               ; HL = MENU_CELLS + row*40
        pop af
.r:     push bc
        push hl
        ld b,40
.c:     ld (hl),0
        set 3,h
        ld (hl),a
        res 3,h
        inc hl
        djnz .c
        push af
        call poll
        pop af
        pop hl
        ld de,40
        add hl,de
        pop bc
        dec c
        jr nz,.r
        ret

; HL = MENU_CELLS + A*40
row_addr:
        push de
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl                   ; *8
        ld d,h
        ld e,l
        add hl,hl
        add hl,hl                   ; *32
        add hl,de                   ; *40
        ld de,MENU_CELLS
        add hl,de
        pop de
        ret

; DE = MENU_CELLS address of (B = col, C = row)
vaddr:
        push hl
        ld a,c
        call row_addr
        ld a,b
        add a,l
        ld l,a
        jr nc,$+3
        inc h
        ex de,hl
        pop hl
        ret

; print: HL = ASCII string (0-terminated), DE = MENU_CELLS address, C = attr.
; Returns DE after the last char.  Codes 01h-07h inside the string set
; the foreground colour (keeping the background of C).
print:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
.l:     ld a,(hl)
        inc hl
        or a
        ret z
        cp 8
        jr c,.col
        push hl
        ld l,a
        ld h,high ATOD
        ld a,(hl)
        pop hl
        ld (de),a
        set 3,d
        ld a,c
        ld (de),a
        res 3,d
        inc de
        jr .l
.col:   rlca
        rlca
        rlca
        rlca
        ld b,a
        ld a,c
        and 8Fh
        or b
        ld c,a
        jr .l

; print raw display codes: HL = codes (0-terminated), DE = MENU_CELLS, C = attr
print_raw:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
        ld a,(hl)
        inc hl
        or a
        ret z
        ld (de),a
        set 3,d
        ld a,c
        ld (de),a
        res 3,d
        inc de
        jr print_raw

; print at (B = col, C = row) with attr in A
print_at:
        push af
        call vaddr
        pop af
        ld c,a
        jr print

; B = the column that centres string HL in 32.  Keeps A, C, HL.
centre_col:
        push af
        push hl
        ld b,0
.n:     ld a,(hl)
        inc hl
        or a
        jr z,.e
        inc b
        jr .n
.e:     ld a,32
        sub b
        srl a
        ld b,a
        pop hl
        pop af
        ret

; print centred on row C, attr A
print_centre:
        call centre_col
        jr print_at

; put one cell: DE = MENU_CELLS address, A = char, C = attr (DE kept)
putc:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
        ld (de),a
        set 3,d
        ld a,c
        ld (de),a
        res 3,d
        ret

; ---------------------------------------------------------------------
; A (0-255) -> 3 columns at DE, leading zeros blank, attr C
print_dec3:
        push af
        ld a,1
        ld (text_dirty),a
        pop af
        ld h,0                          ; set once a digit has shown
        ld b,100
        call .d
        ld b,10
        call .d
        inc h
        ld b,1
.d:     push af
        ld l,0
.s:     sub b
        jr c,.x
        inc l
        jr .s
.x:     ld a,l
        or h
        jr z,.put
        ld h,a
        ld a,l
        add a,20h
.put:   ld (de),a
        set 3,d
        ld a,c
        ld (de),a
        res 3,d
        inc de
        pop af
.s2:    cp b
        ret c
        sub b
        jr .s2
