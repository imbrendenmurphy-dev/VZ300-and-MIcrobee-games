; Records, saving them, and the time trial with its ghost.  2K, kept in every track file (unit 9),
; loaded once to $EE00 and left there.
;
; SAVING.  The only writes to the card are 512-byte blocks inside VMAXSAVE.DAT, which comes with the
; game and never changes size: sector 0 or 1 records (the newer good one counts), 2-6 the ghosts.
; Nothing here touches the directory or the FAT.  Every sector of the file starts with "VMAXSV", its
; number and a version; before a write the sector is read and must carry its own mark, or saving is
; switched off.  Afterwards it is read again and compared.
            org EXT
            jp save_recs            ; (not used)
            jp x_sel
            jp x_ghost
            jp x_race
            jp x_step
            jp x_lap
            jp x_fin
            jp x_over
            jp x_keep
            jp x_level

BUFA        equ $F600               ; two sectors: the ghost, and the lap being recorded
BUFB        equ $F800               ; (the DOS's buffer until the files have been found)
MAXS        equ 246                 ; samples: 8 fields apart, 39 s
; a ghost: 8 mark ; dw lap time ; db samples, start (1/16 pictures), place across ; from 16 on
; samples: db distance covered (1/16 pictures), place across ; dw checksum at 510
; the records: 8 mark ; dw sequence ; 40 recs ; 3 last initials ; dw checksum at 510
G_TIME      equ 8
G_N         equ 10
G_P0        equ 11
G_L0        equ 12
G_DATA      equ 16

; ================================================================ the card
; (lba) = sector A of the save file.  Any picture being sent is stopped first.  Keeps HL.
sector:     push hl
            push de
            ld c,a
            ld a,(pend)
            or a
            push bc
            call nz,stop
            pop bc
            xor a
            ld (pend),a
            ld b,a
            ld hl,(savelba)
            add hl,bc
            ld (lba),hl
            ld hl,(savelba+2)
            ld c,b
            adc hl,bc
            ld (lba+2),hl
            call fix_lba
            pop de
            pop hl
            ret

; Sector A to HL.  C = failed.
x_read:     call sector
            ld a,$51
            call command
            push hl
            call token
            pop hl
            ret c
            ld bc,512
.l:         call spi_in
            ld (hl),a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            call crc
            or a
            ret

; Compare sector A with HL: its first DE bytes.  C = different, or not readable.
x_cmp:      call sector
            ld a,$51
            call command
            push hl
            call token
            pop hl
            ret c
            ld bc,512
            push bc                 ; [flag: B = 2, nothing wrong yet]
.l:         call spi_in
            push af
            ld a,d
            or e
            jr z,.past
            dec de
            pop af
            cp (hl)
            jr z,.ok
            pop af
            xor a
            push af
            jr .ok
.past:      pop af
.ok:        inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            call crc
            pop af
            cp 2
            ret

; HL (512 bytes) over sector A.  C = not done.
x_write:    ld (wsec),a
            ld (wbuf),hl
            ld a,(saveok)
            or a
            scf
            ret z
            ld a,(wsec)             ; is it really ours?
            ld de,8
            call x_cmp
            jr nc,.ours
            ld a,(wsec)
            ld hl,(wbuf)
            ld de,8
            call x_cmp
            jr nc,.ours
            xor a
            ld (saveok),a
            scf
            ret
.ours:      ld b,3
.try:       push bc
            call .once
            jr c,.bad
            ld a,(wsec)
            ld hl,(wbuf)
            ld de,512
            call x_cmp
.bad:       pop bc
            ret nc
            djnz .try
            scf
            ret
.once:      ld a,(wsec)
            call sector
            ld a,$58                ; CMD24
            call command
            ld b,32
.r1:        call spi_in
            bit 7,a
            jr z,.r2
            djnz .r1
            scf
            ret
.r2:        or a
            scf
            ret nz
            call spi_in
            ld a,$FE
            call spi_out
            ld hl,(wbuf)
            ld bc,512
.b:         ld a,(hl)
            call spi_out
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.b
            call crc
            ld b,32
.resp:      call spi_in
            cp $FF
            jr nz,.got
            djnz .resp
            scf
            ret
.got:       and $1F
            push af
            ld hl,0                 ; up to 1.8 s
.busy:      call spi_in
            inc a
            jr z,.ready
            dec hl
            ld a,h
            or l
            jr nz,.busy
            pop af
            scf
            ret
.ready:     pop af
            cp 5
            ret z                   ; (no carry)
            scf
            ret
spi_out:    out (SPI),a
            nop
            nop
            nop
            ret

; HL = a sector's 512 bytes: BC = its checksum, HL -> where it is kept.
sum:        ld de,$5A01
            ld bc,510
.l:         ld a,(hl)
            add a,e
            ld e,a
            add a,d
            rlca
            ld d,a
            inc hl
            dec bc
            ld a,b
            or c
            jr nz,.l
            ld b,d
            ld c,e
            ret
; C = HL's checksum is wrong
check:      call sum
            ld a,(hl)
            cp c
            jr nz,.bad
            inc hl
            ld a,(hl)
            cp b
            ret z
.bad:       scf
            ret
; sign HL as sector A
sign:       push hl
            ex de,hl
            ld hl,mark
            ld bc,8
            ldir
            dec de
            dec de
            ld (de),a
            pop hl
            push hl
            call sum
            ld (hl),c
            inc hl
            ld (hl),b
            pop hl
            ret
mark:       db "VMAXSV",0,1
; C = HL does not carry the mark of sector A
marked:     push hl
            ld c,a
            ld de,mark
            ld b,6
.l:         ld a,(de)
            cp (hl)
            jr nz,.no
            inc hl
            inc de
            djnz .l
            ld a,(hl)
            cp c
            jr nz,.no
            inc hl
            ld a,(hl)
            cp 1
            jr nz,.no
            pop hl
            ret
.no:        pop hl
            scf
            ret

; ================================================================ records
; Save the records (over the older copy).  C = not saved.  Uses the lap-recording buffer.
save_recs:  ld hl,(recbuf)
            push hl
            ld de,8
            add hl,de
            ex de,hl
            ld hl,(seqno)
            inc hl
            ld (seqno),hl
            ld hl,seqno
            ld bc,57                ; with all that follows it
            ldir
            pop hl
            ld a,(recsec)
            xor 1
            push af
            call sign
            pop af
            push af
            call x_write
            pop bc
            ret c
            ld a,b
            ld (recsec),a
            ld a,(level)
            ld (levsaved),a
            ret

; A race begins: save the level if it has been changed.
x_keep:     ld a,(level)
            ld (racelev),a
            ld hl,demo
            ld a,(trial)
            or (hl)
            ret nz
            ld hl,levsaved
            ld a,(level)
            cp (hl)
            ret z
            jr save_recs

; On the select screen, A = 1 up, 2 down: another level.  Not in the middle of a championship.  Keeps BC.
x_level:    ld e,a
            call fixed
            ret nz
            ld a,e
            and 1
            ld a,(level)
            jr z,.down
            add a,2
.down:      dec a
            jp p,.p
            ld a,2
.p:         cp 3
            jr c,.s
            xor a
.s:         ld (level),a
            ld a,5
            jp sfx
; NZ = no choice of level now
fixed:      ld a,(mode)
            or a
            jr z,.one
            ld a,(round)
.one:       ld hl,trial
            or (hl)
            ret
; round the letters: A-Z, space, 0-9
let_more:   inc a
            cp 43
            jr nz,.m1
            ld a,10
            ret
.m1:        cp 11
            jr nz,.m2
            xor a
            ret
.m2:        cp 10
            ret nz
            ld a,17
            ret
let_less:   dec a
            cp 16
            jr nz,.l1
            ld a,9
            ret
.l1:        cp 255
            jr nz,.l2
            ld a,10
            ret
.l2:        cp 9
            ret nz
            ld a,42
            ret
; HL -> the name of the level.  Keeps DE.
levname:    ld a,(level)
            ld hl,s_levels
.l:         or a
            ret z
            dec a
            push de
            ld de,7
            add hl,de
            pop de
            jr .l

; HL -> this track's record: dw lap, dw race, 3 + 3 initials
rec_at:     ld a,(track)
rec_of:     ld hl,recs5
            cp 4
            ret z
            ld l,a
            add a,a
            add a,a
            add a,l
            add a,a
            ld l,a
            ld h,0
            ld bc,recs
            add hl,bc
            ret

; A lap in DE fields / the race in (clock): a record?
x_lap:      call rec_at
            ld a,1
            jr better
x_fin:      call rec_at
            inc hl
            inc hl
            ld de,(clock)
            ld a,2
better:     ld c,(hl)
            inc hl
            ld b,(hl)
            push hl
            ld h,b
            ld l,c
            or a
            sbc hl,de
            pop hl
            ret c
            ret z
            ld (hl),d
            dec hl
            ld (hl),e
            ld hl,newrec
            or (hl)
            ld (hl),a
            ret

; DE = fields -> text 0:00.00 at IX
time100:    ex de,hl
            call timetext
            ld a,l
            add a,a
            ld (ix+6),a
            ret

; ---- the select screen: the records, or the record and the ghost
x_sel:      call rec_at
            push hl
            ld ix,s_rlap+9
            ld bc,4
            call rec_text
            ld hl,s_rlap
            ld bc,31*256+6
            call nc,bufsmall
            pop hl
            ld a,(trial)
            or a
            jr nz,.ghost
            push hl
            call levname
            ld de,s_level+10
            ld bc,6
            ldir
            ld hl,s_level
            ld bc,45*256+8
            call bufsmall
            pop hl
            inc hl
            inc hl
            ld ix,s_rrace+10
            ld bc,5
            call rec_text
            ret c
            ld hl,s_rrace
            ld bc,38*256+5
            jp bufsmall
.ghost:     ld de,(ghtime)
            ld a,d
            inc a
            ld hl,s_noghost
            jr z,.p
            ld ix,s_ghost+6
            call time100
            ld hl,s_ghost
            ld bc,38*256+9
            call bufsmall
            ld a,(ghdirty)          ; still only in memory?
            or a
            ret z
            ld hl,s_unsaved
            ld bc,45*256+7
            jp bufsmall
.p:         ld bc,38*256+9

; As bufprint, but small: 5 rows, with a blank one above and below.  Keeps BC.
bufsmall:   push bc
            push hl
            ld a,c
            and $FE
            ld e,a
            ld d,0
            ld hl,striptab
            add hl,de
            ld e,(hl)
            inc hl
            ld d,(hl)
            ld l,b
            ld h,0
            add hl,hl
            add hl,de
            ld a,c
            and 1
            ld e,a
            ld d,0
            add hl,de
            ex de,hl                ; DE = where, A = 1: the right byte of a strip
            pop hl
.ch:        ld c,a
            ld a,(hl)
            inc hl
            cp $FF
            jr z,.x
            push hl
            push de
            ld l,a
            ld h,0
            ld a,c
            ld b,h
            ld c,l
            add hl,hl
            add hl,hl
            add hl,bc
            ld bc,font
            add hl,bc
            ex de,hl                ; DE = glyph, HL = where
            ld bc,$5AA              ; 5 rows, the paper
            push af
            ld (hl),c
            inc hl
            inc hl
.g:         ld a,(de)
            inc de
            ld (hl),a
            inc hl
            inc hl
            djnz .g
            ld (hl),c
            pop af
            pop hl
            inc hl
            xor 1
            jr nz,.nx
            ld de,STRIP-2
            add hl,de
.nx:        ex de,hl
            pop hl
            jr .ch
.x:         pop bc
            ret
; the time at HL and the initials BC after it, to IX.  C = none
rec_text:   ld e,(hl)
            inc hl
            ld d,(hl)
            ld a,d
            inc a
            scf
            ret z
            dec hl
            add hl,bc
            push hl
            call time100
            pop hl
            ld b,3
.i:         ld a,(hl)
            inc hl
            ld (ix+8),a
            inc ix
            djnz .i
            or a
            ret

; ================================================================ the time trial
; This track's ghost from the card, unless it is in memory already.
x_ghost:    ld a,(track)
            ld hl,ghtrk
            cp (hl)
            ret z
            ld (hl),a
            xor a
            ld (ghdirty),a
            ld hl,$FFFF
            ld (ghtime),hl
            ld a,(saveok)
            or a
            ret z
            ld a,(track)
            add a,2
            push af
            ld hl,(ghbuf)
            call x_read
            pop bc
            ret c
            ld a,b
            ld hl,(ghbuf)
            call marked
            ret c
            push hl
            call check
            pop ix
            ret c
            ld a,(ix+G_N)
            dec a
            cp MAXS-1
            ret nc
            ld l,(ix+G_TIME)
            ld h,(ix+G_TIME+1)
            ld (ghtime),hl
            ret

; Leaving a race or a trial: save a new ghost.
x_over:     xor a
            ld (engon),a
            ld (sfxp+1),a
            call snd_reset
            ld a,(ghdirty)
            or a
            ret z
            ld a,(track)
            add a,2
            push af
            ld hl,(ghbuf)
            call sign
            pop af
            call x_write
            ret c
            xor a
            ld (ghdirty),a
            ret

; The start of a trial, after the race's own preparations.
x_race:     ld hl,s_trial
            ld de,VRAM+32
            call print
            ld a,(s_trial+2)        ; the place in the top line stays a letter
            ld (rank),a
            ld a,9
            ld (lapmax),a
            ld hl,NPICS-400         ; room to get up to speed
            ld (pdist),hl
            ld a,1
            ld (rivals+RC),a
            xor a
            ld (rivals+RL),a
            ld ix,rivals            ; everybody out of sight
            ld de,16
            ld b,NRIV
.p:         ld (ix+RD),e
            ld (ix+RD+1),$20
            add ix,de
            djnz .p
            ; ---- the second colour's craft become see-through: every other dot
            ld ix,RSHIP+NSIZE*8
            ld b,NSIZE
.ent:       push bc
            ld l,(ix+0)
            ld h,(ix+1)
            ld a,(ix+2)             ; four shifts
            add a,a
            add a,a
            ld c,a
.col:       ld b,(ix+3)
            ld e,$CC
.row:       ld a,(hl)
            or e
            ld (hl),a
            inc hl
            ld a,e
            cpl
            ld e,a
            and (hl)
            ld (hl),a
            inc hl
            djnz .row
            dec c
            jr nz,.col
            ld de,8
            add ix,de
            pop bc
            djnz .ent
            ret

; One picture of a trial, after the player has moved.
x_step:     ld hl,(pdist)
            ld de,NPICS
            or a
            sbc hl,de
            jr c,.same
            ld (pdist),hl
            call line
            jr .ghost
.same:      ld a,(lap)
            or a
            jr nz,.rec
            ld h,a                  ; on the way to the line: no clock yet
            ld l,a
            ld (clock),hl
            jr .ghost
.rec:       call record
.ghost:     call play_ghost
            call gaps
            or a
            ret

; 1/16 pictures: how far round this lap
where:      ld hl,(pfrac)
            ld a,(pdist+1)
            ld b,4
.l:         srl a
            rr h
            rr l
            djnz .l
            ret

record:     ld a,(rn)
            cp MAXS
            ret nc
            ld hl,(clock)
            ld de,(rnext)
            or a
            sbc hl,de
            ret c
            ld b,h                  ; a field or more late: that much less far
            ld c,l
            call where1
            ld de,(rlast)
            or a
            sbc hl,de
            jr nc,.pos
            ld hl,0
.pos:       ld a,h
            or a
            ld a,l
            jr z,.fits
            ld a,255
.fits:      ld l,a
            ld h,0
            add hl,de
            ld (rlast),hl
            ld hl,(rptr)
            ld (hl),a
            inc hl
            ld a,(plat)
            ld (hl),a
            inc hl
            ld (rptr),hl
            ld hl,rn
            inc (hl)
            ld hl,(rnext)
            ld de,8
            add hl,de
            ld (rnext),hl
            jr record
; as where, BC fields ago (at most 255)
where1:     push bc
            call where
            pop bc
            ld a,c
            or a
            ret z
            push hl
            ld hl,(pspd)            ; 1/256 a picture = 1/32 sixteenths a field
            ld b,5
.s:         srl h
            rr l
            djnz .s
            ex de,hl
            pop hl
            ld b,c
.l:         or a
            sbc hl,de
            djnz .l
            ret nc
            ld hl,0
            ret

; Over the line.
line:       ld a,(lap)
            or a
            jr nz,.lap
            ld a,7                  ; the start of the first one
            call sfx
            jp .start
.lap:       ld de,(clock)
            push de
            call x_lap
            pop de
            ld hl,(best)            ; this visit's best
            or a
            sbc hl,de
            jr c,.slower
            ld (best),de
.slower:    push de
            ld ix,s_lapt+1
            call time100
            pop de
            ; ---- against the ghost
            ld hl,(ghtime)
            ld a,h
            inc a
            jr nz,.race
            ld hl,s_first
            ld de,s_lapt+9
            ld bc,6
            ldir
            ld de,(clock)
            ld a,8
            jr .new
.race:      or a
            sbc hl,de               ; + = faster
            ld c,12                 ; -
            jr z,.even
            jr nc,.sign
.even:      ld c,11                 ; +
            ex de,hl
            ld hl,0
            or a
            sbc hl,de
.sign:      ld a,c
            ld (s_lapt+9),a
            push af
            ld de,500
            or a
            sbc hl,de
            jr nc,.big
            add hl,de
            jr .small
.big:       ld hl,499
.small:     ld de,50
            call digits
            ld (s_lapt+10),a
            ld de,5
            call digits
            ld (s_lapt+12),a
            ld a,l
            add a,a
            ld (s_lapt+13),a
            ld a,16                 ; .
            ld (s_lapt+11),a
            ld a,10
            ld (s_lapt+14),a
            pop af
            ld de,(clock)
            cp 12
            ld a,8
            jr nz,.said             ; slower
.new:       ld hl,rn                ; ---- a new ghost, if all of the lap was recorded
            ld c,a
            ld a,(hl)
            dec a
            cp MAXS-1
            ld a,c
            jr nc,.said
            ld ix,(recbuf)
            ld (ix+G_TIME),e
            ld (ix+G_TIME+1),d
            ld c,(hl)
            ld (ix+G_N),c
            ld (ghtime),de
            ld hl,(ghbuf)
            ld (recbuf),hl
            ld (ghbuf),ix
            ld a,1
            ld (ghdirty),a
            ld a,9
.said:      call sfx
            ld hl,s_lapm
            call say
.start:     ld hl,lap
            ld a,(hl)
            cp 9
            jr nc,.nine
            inc (hl)
.nine:      ld hl,0
            ld (clock),hl
            ; ---- start recording
            ld ix,(recbuf)
            call where
            ld (rlast),hl
            ld (ix+G_P0),l
            ld a,(plat)
            ld (ix+G_L0),a
            xor a
            ld (rn),a
            ld hl,8
            ld (rnext),hl
            push ix
            pop hl
            ld de,G_DATA
            add hl,de
            ld (rptr),hl
            ; ---- and the ghost goes from its line
            ld hl,(ghbuf)
            ld de,G_N
            add hl,de
            ld a,(hl)
            ld (gleft),a
            inc hl
            ld a,(hl)
            ld (gpos),a
            xor a
            ld (gpos+1),a
            inc hl
            ld a,(hl)
            ld (glat),a
            ld de,G_DATA-G_L0
            add hl,de
            ld (gptr),hl
            ld hl,0
            ld (gtime),hl
            ret

; Put the ghost where it was this long after the line.
play_ghost: ld a,(lap)
            or a
            ret z
            ld hl,(ghtime)
            ld a,h
            inc a
            ret z
.next:      ld hl,(clock)
            ld de,(gtime)
            or a
            sbc hl,de
            ld a,h
            or a
            jr nz,.on
            ld a,l
            cp 8
            jr c,.here
.on:        ld a,(gleft)
            cp 2
            jr c,.last
            dec a
            ld (gleft),a
            ex de,hl
            ld de,8
            add hl,de
            ld (gtime),hl
            ld hl,(gptr)
            ld e,(hl)
            inc hl
            ld a,(hl)
            ld (glat),a
            inc hl
            ld (gptr),hl
            ld hl,(gpos)
            add hl,de
            ld (gpos),hl
            jr .next
.last:      ld a,h                  ; past its finish: straight on
            or a
            ld a,200
            jr nz,.here
            ld a,l
            cp 200
            jr c,.here
            ld a,200
.here:      ld c,a                  ; C = fields since the last sample
            push bc
            ld hl,(gptr)
            ld l,(hl)
            ld h,a
            call umul
            ld b,3
.d8:        srl h
            rr l
            djnz .d8
            ld de,(gpos)
            add hl,de
            xor a                   ; x 16: picture and fraction
            ld b,4
.m16:       add hl,hl
            rla
            djnz .m16
            ld (rivals+RF),hl
            ld (rivals+RD+1),a
            pop bc
            ld a,c                  ; ---- across
            cp 8
            jr c,.a
            ld a,8
.a:         ld hl,(gptr)
            inc hl
            push af
            ld a,(glat)
            ld c,a
            ld a,(hl)
            sub c
            ld l,a
            pop af
            call smul
            sra h
            rr l
            sra h
            rr l
            sra h
            rr l
            ld a,(glat)
            add a,l
            ld (rivals+RL),a
            ret

; ================================================================ data
            include "../build/extra.inc"

wsec:       db 0
wbuf:       dw 0
recsec:     db 0
seqno:      dw 0                    ; ---- keep these together: saved as they are
recs:       ds 40,$FF
initials:   db 17,17,17
level:      db 0                    ; 0 novice, 1 pro, 2 elite
titles:     db 0                    ; championships won: bits 0-2
recs5:      ds 10,$FF               ; the fifth track's (0.7: zeros in an older file)
saveok:     db 0
levsaved:   db 0
ghtrk:      db 255                  ; whose ghost is in memory
ghdirty:    db 0                    ; it isn't on the card
ghtime:     dw $FFFF                ; its lap, $FFFF = none
ghbuf:      dw BUFA
recbuf:     dw BUFB
rptr:       dw 0
rlast:      dw 0
rnext:      dw 0
rn:         db 0
gptr:       dw 0
gpos:       dw 0
gtime:      dw 0
glat:       db 0
gleft:      db 0
extend_:
            assert extend_ <= EXT+2048
            ds EXT+2048-extend_
