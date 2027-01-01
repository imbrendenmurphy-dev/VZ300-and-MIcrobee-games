; TORWAKE: where the sound comes out (S at the books): the speaker, the cassette socket or both, and a test screen for each.  At $D000
;  (snd+1) in the engine is the whole of the setting: the latch bits that may sound.  $21 the speaker's two, $06 the socket's two, $27 all four.
;  The ticks use it as it is; blip.asm and play.asm take their two voices' bits from it; film.asm fills the kernel's gaps by it.
;  It is kept on the card behind the three books (as a fourth one, with one byte in it), and read there by the title.
            include "../build/const.inc"
            include "../build/main.equ"
            org OVL
FROMFILM    equ 6                   ; (fslot): a film of the test screen's: back to it
start:      ld sp,STACK
            call drop
            call tune_off
            xor a
            ld (slot),a
            ld (css),a
            ld (age),a
            ld (inside),a
            ld (fret),a
            ld (busy),a
            ld hl,pan_dev2
            call panel_text
            ld a,$FF                ; (what brought us here chooses nothing)
            ld (held),a
            ld a,(snd+1)
            ld (was),a
            call which
            ld hl,fslot
            ld a,(hl)
            ld (hl),0
            cp FROMFILM
            ld a,4
            jp z,test.at
; ---------------------------------------------------------------- the choice
choose:     xor a
            ld (busy),a
.frame:     call controls
            call clear
            ld hl,t_where1
            ld de,BUF+1*32+1
            call print
            ld hl,OUTS
            ld de,BUF+12*32+2
            ld b,3
            ld a,(mode)
            call list
            ld hl,t_hint1
            ld de,BUF+38*32+1
            call print
            ld hl,t_hint2
            ld de,BUF+45*32+1
            call print
            call present
            ld a,(pressed)
            ld c,a
            ld hl,mode
            ld b,3
            call updown
            jr nc,.same
            ld e,(hl)               ; it counts at once, and says so itself
            ld d,0
            ld hl,MASKS
            add hl,de
            ld a,(hl)
            ld (snd+1),a
            ld a,9
            push bc
            call sfx
            pop bc
.same:      bit 4,c
            jr nz,test
            ld a,c
            and $60                 ; RETURN, W
            jr z,.frame
            call keep
            ld a,2                  ; and to the books, as if fire had ended the last flight
            ld (fret),a
            ld a,FILM_GONE
            ld (fclip),a
            jp attract
; ---------------------------------------------------------------- the test screen of what is chosen
test:       xor a
.at:        ld (line),a
            ld a,$FF
            ld (held),a
            call .draw
            ld a,(line)             ; the first test begins by itself
            or a
            call z,voices
.frame:     call controls
            call .draw
            ld a,(pressed)
            ld c,a
            ld hl,line
            ld b,5
            call updown
            jr nc,.same
            xor a
            ld (busy),a
.same:      ld a,c
            and $60
            jp nz,.back
            bit 4,c
            jr z,.on
            ld a,(line)
            or a
            jr nz,.n0
            call voices
            jr .frame
.n0:        dec a
            jr nz,.n1
            call drums
            jr .frame
.n1:        dec a
            jr nz,.n2
            ld a,F_TUNE           ; four seconds of it: the next picture plays it
            ld (fan),a
            jr .frame
.n2:        dec a
            jr nz,film
            ld a,(busy)
            xor 1
            ld (busy),a
.on:        ld a,(busy)             ; the music of play goes on until something else is chosen
            or a
            jr z,.off
            ld a,TN_VALE
            call tune_on
            jr .frame
.off:       call tune_off
            jr .frame
.back:      call tune_off
            jp choose
.draw:      call clear
            ld a,(mode)
            add a,a                 ; its heading and two lines: three words
            ld b,a
            add a,a
            add a,b
            ld e,a
            ld d,0
            ld hl,ABOUT
            add hl,de
            ld de,BUF+1
            call pword
            ld de,BUF+6*32+1
            call pword
            ld de,BUF+12*32+1
            call pword
            ld hl,TESTS
            ld de,BUF+19*32+2
            ld b,5
            ld a,(line)
            call list
            ld hl,t_hint3
            ld de,BUF+50*32+1
            call print
            jp present
pword:      ld a,(hl)
            inc hl
            push hl
            ld h,(hl)
            ld l,a
            call print
            pop hl
            inc hl
            ret
; The film player's six channels, one after the other and together: a film of its own (tools/scenes7.py); fslot brings us back
film:       call tune_off
            ld a,FROMFILM
            ld (fslot),a
            ld a,FILM_VOICES
            ld (fclip),a
            call drop
.again:     xor a
            ld hl,PLAYU
            ld de,$8000
            ld b,2
            call r_load
            jr c,.again
            xor a
            ld hl,KERNU
            ld de,KERN_ORG
            ld b,8
            call r_load
            jr c,.again
            jp $8000
; ---------------------------------------------------------------- drawing
clear:      ld hl,BUF
            ld de,BUF+1
            ld bc,56*32-1
            ld (hl),$AA
            ldir
            ret
; B lines whose words lie in the table HL, from DE on, six rows each; the heart stands at line A
list:       ld (.a+1),a
            ld c,0
.l:         push bc
            push hl
            push de
.a:         ld a,0
            cp c
            jr nz,.nc
            ld a,G_HEART
            call glyph
            ld a,G_HEART+1
            call glyph
.nc:        pop de
            pop hl
            push hl
            push de
            inc de
            inc de
            inc de
            call pword
            pop hl
            ld bc,6*32
            add hl,bc
            ex de,hl
            pop hl
            inc hl
            inc hl
            pop bc
            inc c
            djnz .l
            ret
; up and down in C move (HL) among B lines.  C(arry) = it has moved
updown:     bit 0,c
            jr z,.d
            ld a,(hl)
            or a
            ret z
            dec (hl)
            scf
            ret
.d:         bit 1,c
            ret z
            ld a,(hl)
            inc a
            cp b
            ret nc                  ; (NC: no further)
            ld (hl),a
            ret                     ; (C, from CP)
which:      ld hl,MASKS             ; the setting -> (mode)
            ld bc,3
            cpir
            ld a,2
            sub c
            ld (mode),a
            ret z
            ret nc
            xor a                   ; (none of the three: the speaker)
            ld (mode),a
            ld a,$21
            ld (snd+1),a
            ret
; ---------------------------------------------------------------- four voices, played here and now
; first each alone, low to high, then all together; and a drum, and a hiss.  Fire is not looked at: they are short
voices:     call shutup
            ld hl,CHORD
            ld b,5
.l:         push bc
            push hl
            call setup
            ld a,(hl)
            call play4
            pop hl
            ld de,17
            add hl,de
            pop bc
            djnz .l
            jr done
drums:      call shutup
            ld b,4
.l:         push bc
            ld hl,DRUM
            call setup
            ld a,1
            ld (bend),a
            ld a,(hl)
            call play4
            xor a
            ld (bend),a
            call hiss
            pop bc
            djnz .l
done:       call snd_reset
            ld a,$FF
            ld (held),a
            ret
shutup:     xor a
            ld (busy),a
            call tune_off
            jp drop
; HL -> four times step (2), width at the start (1), 0; then how many times 20 ms
setup:      ld a,(snd+1)
            ld c,a
            and 7
            ld (play4.ma+1),a       ; two on each line of the speaker, all four on the cassette output's one
            ld (play4.mc+1),a
            ld a,c
            and $26
            ld (play4.mb+1),a
            ld (play4.md+1),a
            ld de,steps
            ld bc,16
            ldir
            ret
play4:      ld (units),a
            ld ix,0
            ld iy,0
            ld hl,(steps+0)
            ld (.sa+1),hl
            ld hl,(steps+4)
            ld (.sb+1),hl
            ld hl,(steps+8)
            ld (.sc+1),hl
            ld hl,(steps+12)
            ld (.sd+1),hl
            ld a,(steps+2)
            ld (.wa+1),a
            ld a,(steps+6)
            ld (.wb+1),a
            ld a,(steps+10)
            ld (.wc+1),a
            ld a,(steps+14)
            ld (.wd+1),a
            ld hl,0
            exx
            ld hl,0
            exx
.unit:
.sa:        ld de,0
.sb:        ld bc,0
            exx
.sc:        ld de,0
.sd:        ld bc,0
            exx
.s:         add hl,de               ; 276 T from here to here: 12,851 a second
            ld a,h
.wa:        cp 0
            sbc a,a
.ma:        and 1
            ld (.xa+1),a
            add ix,bc
            ld a,ixh
.wb:        cp 0
            sbc a,a
.mb:        and $20
            ld (.xb+1),a
            exx
            add hl,de
            ld a,h
.wc:        cp 0
            sbc a,a
.mc:        and 1
            ld (.xc+1),a
            add iy,bc
            ld a,iyh
.wd:        cp 0
            sbc a,a
.md:        and $20
.xa:        or 0
.xb:        or 0
.xc:        or 0
            xor $09                 ; (at rest as everywhere: an output that is off never moves)
            ld (LATCH),a
            exx
            ld a,(cnt4)
            dec a
            ld (cnt4),a
            jp nz,.s
            push hl
            ld hl,.wa+1             ; all of them thin out
            call .thin
            ld hl,.wb+1
            call .thin
            ld hl,.wc+1
            call .thin
            ld hl,.wd+1
            call .thin
            ld a,(bend)             ; a drum falls
            or a
            jr z,.nb
            ld hl,(.sa+1)
            call .fall
            ld (.sa+1),hl
            ld hl,(.sb+1)
            call .fall
            ld (.sb+1),hl
.nb:        pop hl
            ld a,(units)
            dec a
            ld (units),a
            jp nz,.unit
            jr rest
.thin:      ld a,(hl)
            srl a
            srl a
            srl a
            srl a
            neg
            add a,(hl)
            ld (hl),a
            ret
.fall:      ld d,h
            ld e,l
            srl d
            rr e
            srl d
            rr e
            or a
            sbc hl,de
            ret
rest:       ld a,$09
            ld (LATCH),a
            ret
; the engine itself makes a good hiss
hiss:       ld a,(snd+1)
            ld (.m+1),a
            ld hl,$4100
            ld de,1100
.l:         ld a,(hl)
            inc hl
.m:         and $21
            xor $09                 ; (at rest as everywhere: an output that is off never moves)
            ld (LATCH),a
            ld b,8
.w:         djnz .w
            dec de
            ld a,d
            or e
            jr nz,.l
            jr rest
; ---------------------------------------------------------------- the setting kept: a book of its own, behind the three
keep:       ld a,(snd+1)
            ld hl,was
            cp (hl)
            ret z
            ld a,3
            ld (slot),a
            call sv_find
            ld b,0
            jr c,.first
            ld b,a
.first:     push bc
            ld hl,SVN
            ld de,SVN+1
            ld bc,511
            ld (hl),0
            ldir
            ld hl,sv_mark
            ld de,SVN
            ld bc,8
            ldir
            pop af
            inc a
            ld (de),a
            inc de
            ld a,SAVEV
            ld (de),a
            inc de
            ld a,(snd+1)
            ld (de),a
            ld hl,SVN
            call sv_sum
            ld (hl),e
            inc hl
            ld (hl),d
            call sv_put
            ld a,0
            ld (slot),a
            ret nc
            ld hl,m_nosave
            jp message
MASKS:      db $21,$06,$27
            include "../build/sound.inc"
mode:       db 0
line:       db 0
busy:       db 0
was:        db 0
bend:       db 0
units:      db 0
cnt4:       db 0
steps:      ds 16
phase:      dw phase
ovend:
