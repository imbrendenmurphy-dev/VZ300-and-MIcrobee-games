; Records, saving them, the time trial with its ghost, the craft's power and the championship.
; 4K, kept in every track file (units 9 and 10), loaded once to $E800 and left there.
;
; SAVING.  The only writes to the card are 512-byte blocks inside VMAXREC.DAT, which comes with the
; game and never changes size: sector 0 or 1 records (the newer good one counts), 2-9 the ghosts.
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
            jp x_begin
            jp x_level
            jp x_drive
            jp x_bar
            jp x_grid
            jp x_tilt
            jp award
            jp x_cup
            jp demo_drive
            jp x_round
            jp x_top

BUFA        equ $FA00               ; two sectors: the ghost, and the lap being recorded
BUFB        equ $FC00               ; (the DOS's own until the files have been found)
MAXS        equ 246                 ; samples: 16 fields apart, 78 s
; a ghost: 8 mark ; dw lap time ; db samples, start (1/16 pictures), place across ; from 16 on
; samples: db distance covered (1/8 pictures), place across ; dw checksum at 510
; the records: 8 mark ; dw sequence ; 80 recs ; 3 last initials ; level ; - ; pilot (all that 1.0 knew) ;
; 4 mark2 ; 70 more recs ; 3 cups won ; dw checksum at 510.  The last two tracks have short laps and share sector 15.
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
mark:       db "VMAXSV",0,2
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
            cp 2
            jr nz,.no
            pop hl
            ret
.no:        pop hl
            scf
            ret

; ================================================================ records
; At the start: is the save file there and ours?  Then take the records from it.
x_init:     ld a,255
            ld (ghtrk),a
            ld hl,(savelba)
            ld a,h
            or l
            ld hl,(savelba+2)
            or h
            or l
            ret z
            xor a
.l:         ld (wsec),a
            ld hl,BUFA
            call x_read
            ret c
            ld a,(wsec)
            ld hl,BUFA
            call marked
            ret c                   ; not ours, or in pieces: no saving at all
            ld a,(wsec)
            cp 2
            jr nc,.next
            ld hl,BUFA
            call check
            jr c,.next              ; a save was cut short: the other one counts
            ld hl,(BUFA+8)
            ld de,(seqno)
            or a
            sbc hl,de
            jp m,.next
            add hl,de
            ld (seqno),hl
            ld hl,BUFA+10
            ld de,recs
            ld bc,86
            ldir
            ld b,4                  ; version 1.0 knew eight tracks
.new:       ld a,(de)
            cp (hl)
            jr nz,.old
            inc hl
            inc de
            djnz .new
            ld bc,73
            ldir
.old:
            ld a,(level)
            cp 3
            jr c,.lev
            xor a
            ld (level),a
.lev:       ld a,(pilot)
            cp 6
            jr c,.pil
            xor a
            ld (pilot),a
.pil:       call levkey
            ld (levsaved),a
            ld a,(wsec)
            ld (recsec),a
.next:      ld a,(wsec)
            inc a
            cp 16
            jr nz,.l
            ld a,1
            ld (saveok),a
            ret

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
            ld bc,165               ; with all that follows it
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
            call levkey
            ld (levsaved),a
            ret
; the level and the pilot in one
levkey:     ld a,(pilot)
            add a,a
            add a,a
            push hl
            ld hl,level
            add a,(hl)
            pop hl
            ret

; A race begins: save the level if it has been changed.
x_keep:     ld a,(level)
            ld (racelev),a
            ld hl,demo
            ld a,(trial)
            or (hl)
            ret nz
            call levkey
            ld hl,levsaved
            cp (hl)
            ret z
            jp save_recs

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
rec_of:     cp 8                    ; (the other things saved lie between the eighth and the ninth)
            jr c,.a
            inc a
.a:         ld l,a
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
            call ghsec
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
            ld a,(track)
            cp 14
            jr nz,.whole
            push ix                 ; the second half of a shared one
            pop de
            ld h,d
            ld l,e
            inc h
            ld bc,254
            ldir
.whole:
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
            call ghsec
            ld hl,(ghbuf)
            jr c,.sign
            push hl                 ; ---- two short ones in a sector: the other one again first
            pop ix
            ld a,(ix+G_N)
            cp 120                  ; (over 38 s: no room)
            ret nc
            ld a,15
            ld hl,(recbuf)
            push hl
            call x_read
            pop de
            ret c
            push de
            ld a,(track)
            sub 13
            add a,d
            ld d,a
            ld hl,(ghbuf)
            ld bc,254
            ldir
            pop hl
            ld a,15
.sign:      ld (ghout),hl
            push af
            call sign
            pop af
            ld hl,(ghout)
            call x_write
            ret c
            xor a
            ld (ghdirty),a
            ret
; A = the sector for this track's ghost. NC = a shared one
ghsec:      ld a,(track)
            add a,2
            cp 15
            ret c
            ld a,15
            ret

; The start of a trial, after the race's own preparations.
x_race:     ld hl,s_trial
            ld de,VRAM+32
            call print
            ld a,(s_trial+2)        ; the place in the top line stays a letter
            ld (rank),a
            ld a,9
            ld (lapmax),a
            ld hl,(npics)           ; room to get up to speed
            ld de,-400
            add hl,de
            ld (pdist),hl
            ld a,(pteam)            ; the ghost has the same hull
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
            ; ---- that hull's sprites become see-through: every other dot
            ld ix,RSHIP
            ld de,NSIZE*8
            ld a,(pteam)
.tm:        or a
            jr z,.tm1
            add ix,de
            dec a
            jr .tm
.tm1:       ld b,NSIZE
.ent:       push bc
            ld l,(ix+0)
            ld h,(ix+1)
            ld c,4                  ; four shifts
.shift:     push hl
            ld b,(ix+2)             ; columns
.col:       push bc
            ld e,$CC
            bit 1,(hl)              ; from an odd row?
            jr z,.ev
            ld e,$33
.ev:        inc hl
            ld a,LOW(cells+90)
            sub (hl)
            inc hl
            ld b,0
.n:         inc b
            sub 6
            jr nc,.n                ; rows + 1
            jr .row1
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
.row1:      djnz .row
            pop bc
            djnz .col
            pop hl
            ld e,(ix+4)
            ld d,(ix+5)
            add hl,de
            dec c
            jr nz,.shift
            ld de,8
            add ix,de
            pop bc
            djnz .ent
            ret

; One picture of a trial, after the player has moved.
x_step:     ld hl,(pdist)
            ld de,(npics)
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
.pos:       srl h                   ; kept in eighths
            rr l
            ld a,h
            or a
            ld a,l
            jr z,.fits
            ld a,255
.fits:      ld l,a
            ld h,0
            add hl,hl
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
            ld de,16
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
            ld hl,16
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
            cp 16
            jr c,.here
.on:        ld a,(gleft)
            cp 2
            jr c,.last
            dec a
            ld (gleft),a
            ex de,hl
            ld de,16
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
            cp 16
            jr c,.a
            ld a,16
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
            sra h
            rr l
            ld a,(glat)
            add a,l
            ld (rivals+RL),a
            ret

; ================================================================ power
; The craft runs on (power), 0 to $FFFF.  Every picture takes some, by the distance covered; walls and
; other craft take more.  The lane after the line puts it back.  With none left it only limps.
VLIMP       equ $230
SCRAPE      equ 420                 ; a picture along the wall
KNOCK       equ 480                 ; a picture against somebody
CHARGE      equ 1360                ; a picture in the lane: three quarters of a full one at top speed
LOWPOW      equ $30                 ; (high byte) the warning

; A race begins.
x_begin:    call x_keep
            ld hl,$FFFF
            ld (power),hl
            ld a,l
            ld (barold),a
            xor a
            ld (plow),a
            ld (charging),a
            ld hl,demo              ; what a picture costs: by track and level
            or (hl)
            ld a,0
            jr nz,.l
            ld a,(racelev)
.l:         ld e,a
            ld d,0
            ld hl,TRK
            add hl,de
            ld a,(hl)
            ld (drate),a
            call nobar
            ret nz
            ld b,2                  ; the gauge's edges
            ld hl,VRAM+32+25
.e:         push bc
            ld b,6
.e1:        ld (hl),$55
            inc hl
            djnz .e1
            ld de,32*4-6
            add hl,de
            pop bc
            djnz .e
            ret
; NZ = no gauge: the demo
nobar:      ld a,(demo)
            or a
            ret

x_drive:    call C_DRIVE
            xor a
            ld h,a                  ; every other picture: speed / 16 x its rate / 16
            ld l,a
            ld a,(hudt)
            rra
            jr c,.free
            ld hl,(pspd)
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,(drate)
            ld l,a
            call umul
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld l,h
            ld h,0
.free:      ld de,(xdrain)          ; the turbo
            add hl,de
            ld a,(plat)             ; along the wall?
            or a
            jp p,.p
            neg
.p:         ld de,SCRAPE
            cp WALL-1
            jr c,.nowall
            add hl,de
.nowall:    ld a,(bumped)
            or a
            jr z,.nobump
            xor a
            ld (bumped),a
            ld de,KNOCK
            ld a,(ptough)
            or a
            jr z,.kn
            ld de,KNOCK/2
.kn:        add hl,de
.nobump:    ex de,hl
            ld hl,(power)
            or a
            sbc hl,de
            jr nc,.some
            ld hl,0
.some:      ; ---- in the lane?
            xor a
            ld (charging),a
            ld a,(meta+25)
            or a
            jr z,.out
            ld b,-31                ; its middle
            dec a
            jr z,.in
            ld b,0
            dec a
            jr z,.in
            ld b,31
.in:        ld a,(plat)
            sub b
            jp p,.q
            neg
.q:         cp 20
            jr nc,.out
            ld de,CHARGE
            add hl,de
            jr nc,.nf
            ld hl,$FFFF
.nf:        ld a,1
            ld (charging),a
            ld a,h                  ; the note climbs with it
            srl a
            add a,80
            ld (fx_charge),a
            add a,24
            ld (fx_charge+1),a
            ld a,(sfxp+1)
            or a
            ld a,11
            call z,sfx              ; (after the lap's own sound)
.out:       ld (power),hl
            ; ---- warnings
            ld a,h
            cp LOWPOW+16
            jr c,.lowish
            xor a
            ld (plow),a
            ret
.lowish:    ld b,a
            cp LOWPOW
            ld a,(plow)
            jr nc,.empty
            or a
            jr nz,.empty
            inc a
            ld (plow),a
            ld de,s_low
.warn:      ld a,12
            call sfx
            ex de,hl
            jp say
.empty:     ld a,h
            or l
            ret nz
            ld hl,(pspd)            ; ---- nothing left: limp
            ld de,VLIMP
            or a
            sbc hl,de
            jr c,.slow
            ld de,20
            or a
            sbc hl,de
            jr nc,.d
            ld hl,0
.d:         ld de,VLIMP
            add hl,de
            ld (pspd),hl
.slow:      ld a,(plow)
            cp 2
            ret nc
            ld a,2
            ld (plow),a
            ld de,s_out
            jr .warn

; The gauge, 24 dots, when it has changed.  (After the top line's digits.)
x_bar:      ld a,(hudt)
            rra
            ret nc
            call nobar
            ret nz
            ld a,(power+1)
            ld l,a
            ld h,0
            ld d,h
            ld e,l
            add hl,hl
            add hl,de
            add hl,hl
            add hl,hl
            add hl,hl
            ld c,h                  ; dots
            ld b,0                  ; colour
            cp LOWPOW+16
            jr nc,.c1
            ld b,$FF
.c1:        ld a,(charging)
            or a
            jr z,.c2
            ld a,(hudt)             ; flickers as it fills
            and 4
            jr z,.c2
            ld b,$55
.c2:        ld a,b
            and $E0
            or c
            ld hl,barold
            cp (hl)
            ret z
            ld (hl),a
            ld hl,VRAM+32*2+25
            ld e,6
.col:       push de
            ld a,c                  ; dots in this column, 0 to 4
            cp 4
            jr c,.n
            ld a,4
.n:         ld d,a
            ld a,c
            sub d
            ld c,a
            push hl
            ld e,d
            ld d,0
            ld hl,masks
            add hl,de
            ld a,(hl)
            pop hl
            ld d,a
            and b
            ld e,a
            ld a,d
            cpl
            and $AA
            or e
            ld (hl),a
            ld de,32
            push hl
            add hl,de
            ld (hl),a
            add hl,de
            ld (hl),a
            pop hl
            inc hl
            pop de
            dec e
            jr nz,.col
            ret
masks:      db 0,$C0,$F0,$FC,$FF

; A rival DE across from the road's middle, near knot C, where the road may be turned about its middle
; (a corkscrew, or a banked bend from a level one): DE = across, (tilted) = rows down.  Keeps BC.
x_tilt:     xor a
            ld (tilted),a
            ld a,(lf)               ; the nearer knot
            add a,8
            rra
            rra
            rra
            rra
            and 1
            add a,c
            cp 10
            jr c,.k
            ld a,9
.k:         ld l,a
            srl l
            ld h,0
            push de
            ld de,meta+26
            add hl,de
            pop de
            rra
            ld a,(hl)
            jr nc,.lo
            rrca
            rrca
            rrca
            rrca
.lo:        and 15
            ret z
            ld l,a                  ; ---- up to 22 degrees: near enough
            add a,2
            and 15
            cp 5
            jr nc,.far
            ld a,e
            sra a
            sra a
            bit 0,l
            jr z,.q
            sra a
.q:         bit 3,l
            jr nz,.neg
            neg
.neg:       ld (tilted),a
            ret
.far:       ld a,l
            push bc
            ld l,a
            ld h,0
            ld bc,turns
            add hl,hl
            add hl,bc
            ld a,(hl)               ; ---- down: - across x sine x 2/3
            inc hl
            ld c,(hl)
            push bc                 ; [cosine]
            ld l,e
            or a
            jp p,.up
            neg                     ; (turned the other way)
            push de
            call smul
            pop de
            ld a,l
            add a,a
            ld a,h
            adc a,0
            jr .set
.up:        push de
            call smul
            pop de
            ld a,l
            add a,a
            ld a,h
            adc a,0
            neg
.set:       ld (tilted),a
            pop bc
            ld a,c
            ld l,e
            call smul
            ld a,l
            add a,a
            ld a,h
            adc a,0
            call sext
            ex de,hl
            pop bc
            ret
turns:      db 0,255, 17,250, 32,236, 47,212, 60,180, 70,142, 78,98, 83,50
            db -85,0, -83,50, -78,98, -70,142, -60,180, -47,212, -32,236, -17,250      ; sine x 85, cosine x 255

; ================================================================ a race's setting up; the championship
; The rivals' pace, their colours and places.
x_grid:
            ld de,(TRK+3)           ; their pace on this track
            call level_at           ; and at this level
            ld c,(hl)
            inc hl
            ld b,(hl)
            inc hl
            push hl
            ex de,hl
            add hl,bc
            ex de,hl
            pop hl
            ld c,(hl)
            inc hl
            ld b,(hl)
            ld (ease),bc
            ld a,(mode)             ; a championship: faster every round
            or a
            jr z,.p0
            ld hl,rpace
            ld a,(round)
            ld c,a
            ld b,0
            add hl,bc
            ld l,(hl)
            ld a,(racelev)          ; (half as much at pro, a quarter at elite)
            or a
            jr z,.full
.half:      srl l
            dec a
            jr nz,.half
.full:      ld h,b
            add hl,de
            ex de,hl
.p0:        ld ix,rivals
            ld b,NRIV
.pace:      ld l,(ix+RB)
            ld h,(ix+RB+1)
            add hl,de
            ld (ix+RB),l
            ld (ix+RB+1),h
            push de
            ld l,(ix+RD)            ; from this track's line
            ld h,(ix+RD+1)
            ld de,(npics)
            add hl,de
            ld (ix+RD),l
            ld (ix+RD+1),h
            ld de,16
            add ix,de
            pop de
            djnz .pace
            jp C_GRID

; Another cup, if no round has been run yet: C = the keys.  Z = no.
x_cup:      ld a,(round)
            or a
            jr z,.yes
            xor a
            ret
.yes:       ld a,(cup)
            bit 2,c
            jr nz,.less
            inc a
            cp 3
            jr c,.set
            xor a
            jr .set
.less:      dec a
            jp p,.set
            ld a,2
.set:       ld (cup),a
            call x_round
            or 1
            ret
; this round's track
x_round:            ld a,(cup)
            ld e,a
            add a,a
            add a,a
            add a,e
            ld hl,round
            add a,(hl)
            ld e,a
            ld d,0
            ld hl,cups
            add hl,de
            ld a,(hl)
            ld (track),a
            ret
; HL -> cup A's name.  Changes DE
cupname:    ld e,a
            add a,a
            add a,a
            add a,a
            sub e
            ld e,a
            ld d,0
            ld hl,s_cups
            add hl,de
            ret
; HL -> the top line on a round's page.  NZ = always.
x_top:      ld a,(cup)
            call cupname
            ld de,s_round
            ld bc,6
            ldir
            ld a,(round)
            inc a
            ld (s_round+17),a
            dec a
            ld hl,s_rchg
            jr z,.c
            ld hl,s_rrun
.c:         ld de,s_round+21
            ld bc,11
            ldir
            ld hl,s_round
            ret

; HL -> this level's figures
level_at:   ld a,(demo)
            or a
            ld a,0
            jr nz,.l
            ld a,(racelev)
.l:         add a,a
            add a,a
            ld c,a
            ld b,0
            ld hl,levels
            add hl,bc
            ret

; HL -> who is in each place on the grid this round
lineup_at:  ld a,(round)
            ld l,a
            add a,a
            add a,a
            add a,l
            ld l,a
            ld h,0
            ld de,lineup
            add hl,de
            ret

; Share out the points: (order) and (rank) say who came where.
award:      ld iy,order
            ld ix,prizes
            ld b,1                  ; place
.l:         ld a,(rank)
            cp b
            ld e,5
            jr z,.who               ; the player
            ld a,(iy+0)
            inc iy
            sub LOW(rivals)
            rrca
            rrca
            rrca
            rrca
            push af
            call lineup_at
            pop af
            ld e,a
            ld d,0
            add hl,de
            ld e,(hl)
.who:       ld d,0
            ld hl,gained
            add hl,de
            ld a,(ix+0)
            inc ix
            ld (hl),a
            ld hl,points
            add hl,de
            add a,(hl)
            ld (hl),a
            inc b
            ld a,b
            cp 7
            jr nz,.l
            jp C_OVER

; by level: added too, and how much a rival far in front eases off
levels:     dw -20,-40
            dw 20,-20
            dw 27,0
; a championship: added again each round, points by place, and who is in each place on the
; grid (the fastest craft is at the front)
rpace:      db 0,4,8,12,16
prizes:     db 10,6,4,3,2,1
lineup:     db 0,1,2,3,4
            db 1,0,2,4,3
            db 2,0,1,3,4
            db 1,2,0,3,4
            db 0,2,1,4,3

; The demo's driver: C = somebody pressed something, or it has been on long enough.
demo_drive: ld a,(held)
            or a
            scf
            ret nz
            ld hl,(demot)
            inc hl
            ld (demot),hl
            ld de,700
            or a
            sbc hl,de
            ccf
            ret c
            ld a,(state)
            dec a
            ret nz
            ; ---- make for the middle, or past whoever is in front
            ld c,0
            ld ix,rivals
            ld de,16
            ld b,NRIV
.r:         ld a,(ix+RG+1)
            or a
            jr nz,.no
            ld a,(ix+RG)
            cp 110
            jr nc,.no
            ld a,(plat)
            sub (ix+RL)
            add a,21
            cp 43
            jr nc,.no
            ld a,(ix+RL)
            sub 26
            bit 7,(ix+RL)
            jr z,.set
            add a,52
.set:       ld c,a
.no:        add ix,de
            djnz .r
            ; ---- steering that holds the bend at this speed, and a quarter of what is left to go
            ld a,(plat)
            ld b,a
            ld a,c
            sub b
            sra a
            sra a
            push af
            ld hl,(pspd)
            add hl,hl
            add hl,hl
            add hl,hl
            add hl,hl
            ld a,h                  ; speed / 16
            srl a
            add a,h
            ld hl,(bend)
            call smul
            add hl,hl
            add hl,hl
            pop af
            add a,h
            ld b,a
            ld a,(pspd+1)           ; barely moving: straight ahead
            or a
            jr z,.slow
            ld a,b
.slow:      ; ---- smoothly: 2 a picture as a player's, but none for a difference of 1
            ld hl,steer
            sub (hl)
            jp m,.less
            cp 2
            ld a,(hl)
            jr c,.set2
            add a,2
            jr .set2
.less:      cp -1
            ld a,(hl)
            jr nc,.set2
            sub 2
.set2:      or a                    ; with no key down c_drive takes 2 off
            jr z,.st
            jp m,.neg
            add a,4
.neg:       sub 2
.st:        ld (hl),a
            ld a,1                  ; always on the power
            ld (held),a
            xor a
            ld (pressed),a
            ret

power:      dw 0
drate:      db 0
plow:       db 0                    ; 1 it has said so, 2 empty
charging:   db 0
barold:     db 0

; ================================================================ data
            include "../build/extra.inc"

wsec:       db 0
wbuf:       dw 0
recsec:     db 0
seqno:      dw 0                    ; ---- keep these together: saved as they are
recs:       ds 80,$FF
initials:   db 17,17,17
level:      db 0                    ; 0 novice, 1 pro, 2 elite
            db 0                    ; (the cups of 1.0)
pilot:      db 0                    ; who the player is: JINX VEGA ROOK KITE JUNO MOSS
mark2:      db "VMX2"
            ds 70,$FF               ; tracks 9 to 15
wins:       db 0,0,0                ; bronze, silver, gold: bits 0-2 by level
ghout:      dw 0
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
            assert extend_ <= EXT+4096
            ds EXT+4096-extend_
