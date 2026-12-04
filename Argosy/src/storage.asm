; Fixed RAM routine. Copy the small record through a fixed buffer while
; VZDOS owns the two expansion windows and its own stack.
; The record: the pilot (SAVE_LEN bytes) and a checksum, as it always was;
; then "M", the contracts (JOB_LEN) and theirs.  A pilot saved before there
; were any has no "M".
XFER_LEN        equ SAVE_LEN+1+1+JOB_LEN+1
JOB_AT          equ transfer+SAVE_LEN+2
save_pilot:
        xor a
        call pack_pilot
        ld hl,$5348
        ld (save_buf),hl
        ld hl,save_buf
        ld de,transfer
        ld bc,SAVE_LEN
        ldir
        call checksum
        ld (transfer+SAVE_LEN),a
        ld a,'M'
        ld (transfer+SAVE_LEN+1),a
        ld hl,contract
        ld de,JOB_AT
        ld bc,JOB_LEN
        ldir
        call job_sum
        ld (JOB_AT+JOB_LEN),a
        ld a,1
        jr pilot_io
load_pilot:
        xor a
        call pilot_io
        ret c
        ld hl,transfer
        ld de,save_buf
        ld bc,SAVE_LEN
        ldir
        ld a,1
        call pack_pilot
        call apply_hull
        ld hl,contract                  ; no contracts, unless it has some
        ld b,JOB_LEN
        xor a
        ld (job_lost),a
.none:  ld (hl),a
        inc hl
        djnz .none
        ld a,(transfer+SAVE_LEN+1)
        cp 'M'
        jr nz,.ok
        call job_sum
        ld hl,JOB_AT+JOB_LEN
        cp (hl)
        jr nz,.ok
        ld hl,JOB_AT
        ld de,contract
        ld bc,JOB_LEN
        ldir
.ok:    or a
        ret
pilot_io:
        di
        im 1
        ld (save_op),a
        ld (game_sp),sp
        ld sp,$f800
        ld a,($7cff)
        out ($37),a
.open:  ld hl,$f800
        ld ($fb80),hl
        ld hl,pilot_file
        ld a,1
        call $5f00
        di
        ld a,($fb03)
        cp 1
        jp nz,.bad
        ld a,($fb05)
        cp 1
        jp z,.bad
        ld a,1
        call $5f03
        di
        ld hl,$f800
        ld de,signature
        ld b,8
.check: ld a,(de)
        cp (hl)
        jp nz,.bad
        inc hl
        inc de
        djnz .check
        ld a,(save_op)
        cp 2
        jr z,.verify
        or a
        jr nz,.write
        ld de,transfer
        ld bc,XFER_LEN
        ldir
        ld hl,(transfer)
        ld de,$5348
        or a
        sbc hl,de
        jp nz,.bad
        call checksum
        ld hl,transfer+SAVE_LEN
        cp (hl)
        jp nz,.bad
        jr .ok
.verify:ld de,transfer
        ld b,XFER_LEN
.compare:
        ld a,(de)
        cp (hl)
        jp nz,.bad
        inc hl
        inc de
        djnz .compare
        jr .ok
.write: ld hl,($568c)      ; VZDOS 2.32 sector writer begins LD A,L / LD (FA26),A
        ld de,$327d
        or a
        sbc hl,de
        jp nz,.bad
        ld hl,($568e)
        ld de,$fa26
        or a
        sbc hl,de
        jp nz,.bad
        ld hl,transfer
        ld de,$f808
        ld bc,XFER_LEN
        ldir
        ld hl,($fb06)
        ld a,($fb08)
        ld e,a
        call $568c
        di
        ld hl,$ffff
        ld ($fb06),hl
        ld ($fb08),hl
        ld a,2
        ld (save_op),a
        jp .open
.ok:    or a
        jr .return
.bad:   scf
.return: push af
        pop bc                  ; (BC: the stack moves)
        ld a,7
        out ($37),a
        ld sp,(game_sp)
        ld a,$5e
        ld i,a
        im 2
        xor a                   ; (poll turns interrupts on, at the right
        ld (irq_armed),a        ; end of the field: the DOS may leave us
        push bc
        pop af
        ret                     ; anywhere in it)
job_sum:
        ld hl,JOB_AT
        ld b,JOB_LEN
        ld a,$5a
        jr checksum.sum
checksum:
        ld hl,transfer
        ld b,SAVE_LEN
        xor a
.sum:   rlca
        xor (hl)
        inc hl
        djnz .sum
        ret
signature: db "ARGOSY01"
pilot_file: db '"ARGPILOT"',0
save_op: db 0
game_sp: dw 0
transfer: ds XFER_LEN

