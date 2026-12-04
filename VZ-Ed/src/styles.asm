; ===========================================================================
;  styles.asm (1.0) - *bold* and _underline_
;
;  The marks stay in the text.  A mark opens a style if the character before it
;  is not a letter, digit or the same mark, the one after it is not a space or
;  the same mark, and a closing mark follows within 250 characters on the same
;  line; it closes one if the character before it is not a space and the one
;  after it is not a letter or digit.  (So 5 * 3, a_file_name and ** are just
;  text.)  The marks have the style too.  BASIC programs have no styles.
;
;  st_pass finds the styles of the text on the screen: two bitmaps at STY (one
;  bit a cell: bold, then underline at +64), the new ones being made at +128.
;  The hi-res and graphics styles draw from them (st_at).  In the two text
;  styles split shows them: it switches the 6847's colour set (green / orange)
;  while the beam draws each line, only while waiting for a key.
; ===========================================================================
STY     equ $9600           ; (DPTR / overlay RAM: st_clr after those used it)
        assert (STY&255) == 0
        assert STY+256 <= VARS
; scratch, in LIN (free once the screen is drawn)
SPLA    equ $9200           ; the beam code runs here (the overlay area)
SPLN    equ 768
spS     equ $8736
spP     equ $8738
spE     equ $873A           ; end of the row above
sph     equ $873C           ; the walk: pointer, state, character before
stspc   equ $873E
spd     equ $873F
spk     equ $8740
spn     equ $8742
spF     equ $8743           ; 1 = a key doesn't stop st_pass

st_clr: ld hl,STY           ; forget the styles shown
        ld b,0
        xor a
sc_l:   ld (hl),a
        inc hl
        djnz sc_l
        ld (stany),a
        ret

; ---- the rule.  HL = pointer, C = style now (1 bold, 2 underline), D = the
; character before.  Uses no text position, so overlays walk with it too.
st_ini: ld a,(gs)           ; start of a walk
        ld (st_gl+1),a
        ld c,0
        ld d,10
        ret
st_inc: inc hl              ; next character (over the gap)
        ld a,l
st_gl:  cp 0                ; low byte of gs (st_ini)
        ret nz
        push de
        ld de,(gs)
        or a
        sbc hl,de
        add hl,de
        pop de
        ret nz
        ld hl,(ge)
        ret
st_pk:  ld a,h              ; A = the character at HL, a line feed at the end
        cp BUFE/256
        ld a,10
        ret nc
        ld a,(hl)
        ret
st_al:  cp '0'              ; C = A is a letter or digit (A kept)
        ccf
        ret nc
        cp '9'+1
        ret c
        cp 'A'
        ccf
        ret nc
        cp 'Z'+1
        ret c
        cp 'a'
        ccf
        ret nc
        cp 'z'+1
        ret
st_cl:  ld a,d              ; Z = the mark at HL can close
        cp 33
        jr c,st_no
        push hl
        call st_inc
        call st_pk
        pop hl
        call st_al
        jr c,st_no
        xor a
        ret
st_no:  or 1
        ret

st_step: ld a,(hl)          ; one character: A = its style, E = 1 if it is a mark;
        cp '*'              ; HL C D moved on (B kept)
        ld e,1
        jr z,st_m
        inc e
        cp '_'
        jr z,st_m
        ld d,a
        ld e,0
        cp 10
        jr nz,st_s
        ld c,e              ; the end of a line ends every style
st_s:   call st_inc
        ld a,c
        ret
st_m:   push bc
        ld b,a              ; B = the mark
        ld a,c
        and e
        jr z,st_op
        call st_cl
        jr nz,st_pl
        ld d,b              ; closes
        pop bc
        ld a,c
        xor e
        ld e,c              ; (the mark itself still has the style)
        ld c,a
        ld a,e
        ld e,1
        jr st_mx
st_op:  ld a,d
        cp b
        jr z,st_pl
        call st_al
        jr c,st_pl
        push hl
        push de
        call st_inc
        call st_pk
        cp b
        jr z,st_nc
        cp 33
        jr c,st_nc
        ld c,250
st_lk:  ld d,a
        call st_inc
        call st_pk
        cp 10
        jr z,st_nc
        cp b
        jr nz,st_ln
        call st_cl
        ld a,b
        jr z,st_yes
st_ln:  dec c
        jr nz,st_lk
st_nc:  pop de
        pop hl
st_pl:  ld d,b              ; just a character
        pop bc
        ld e,0
        jr st_s
st_yes: pop de
        pop hl
        ld d,b
        pop bc
        ld a,c
        or e
        ld c,a
        ld e,1
st_mx:  push af
        call st_inc
        pop af
        ret

; ---- the styles of the rows on the screen.  C = a key was pressed: not done
st_pass: ld hl,STY+128
        ld b,128
sp_0:   ld (hl),0
        inc hl
        djnz sp_0
        ld a,(basmode)
        or a
        jp nz,sp_dif
        ld a,(wrap)
        or a
        jr z,sp_1
        call srows_w
        jr sp_2
sp_1:   call srows_nw
sp_2:   call st_ini
        ld hl,SRS
        ld (spS),hl
        ld hl,SRP
        ld (spP),hl
        ld hl,$FFFF
        ld (spE),hl
        ld ix,STY+128+4
        ld a,(docrows)
        ld b,a
sp_row: push bc
        call sp_poll
        jp nz,sp_ab
        ld hl,(spS)
        ld c,(hl)
        inc hl
        ld b,(hl)           ; BC = the row's first position
        inc hl
        ld (spS),hl
        ld hl,(spP)
        ld a,(hl)
        inc hl
        ld (spP),hl
        ld (spn),a
        or a
        jr nz,sp_3
        ld bc,4             ; nothing on it
        add ix,bc
        jp sp_nr
sp_3:   ld hl,(spE)
        or a
        sbc hl,bc
        ld hl,0
        ld (spk),hl
        jr z,sp_go          ; it goes on from the row above
        push bc             ; else from the start of its line
        ld h,b
        ld l,c
        ld a,(wrap)
        or a
        jr z,sp_nw
        call ls_of
        jr sp_ls
sp_nw:  ld de,(hs)
        or a
        sbc hl,de
sp_ls:  ex de,hl
        pop hl
        push hl
        or a
        sbc hl,de
        ld (spk),hl         ; characters before the row
        ex de,hl
        call log2phys
        ld (sph),hl
        ld hl,$0A00         ; no style, a line feed before
        ld (stspc),hl
        pop bc
sp_go:  ld a,(spn)
        ld l,a
        ld h,0
        add hl,bc
        ld (spE),hl
        ld hl,(stspc)
        ld c,l
        ld d,h
        ld hl,(sph)
sp_pf:  push hl
        ld hl,(spk)
        ld a,h
        or l
        dec hl
        ld (spk),hl
        ld a,l
        pop hl
        jr z,sp_co
        or a
        call z,sp_poll
        jr nz,sp_pk
sp_pw:  call st_step
        jr sp_pf
sp_pk:  ld a,(spk)          ; (NZ from or a: not a 256th one; or a key)
        or a
        jr nz,sp_pw
        jp sp_ab
sp_co:  ld b,32
sp_c:   ld a,(spn)
        or a
        jr z,sp_z
        dec a
        ld (spn),a
        call st_step
sp_z:   rra
        rl (ix+0)
        rra
        rl (ix+64)
        ld a,b
        dec a
        and 7
        jr nz,sp_c1
        inc ix
sp_c1:  djnz sp_c
        ld (sph),hl
        ld l,c
        ld h,d
        ld (stspc),hl
sp_nr:  pop bc
        dec b
        jp nz,sp_row
sp_dif: ld hl,STY           ; what changed is drawn again
        ld de,STY+128
        ld bc,$8000
sd_l:   ld a,(de)
        or c
        ld c,a
        ld a,(de)
        xor (hl)
        jr z,sd_n
        call sd_ch
        ld a,(de)
        ld (hl),a
sd_n:   inc hl
        inc de
        djnz sd_l
        ld a,c
        ld (stany),a
        or a
        ret
sd_ch:  push hl
        push bc
        ld c,a
        ld a,l
        and 63
        ld l,a
        ld h,0
        add hl,hl
        add hl,hl
        add hl,hl
        push de
        ld de,OLD
        add hl,de
        pop de
        ld b,8
sd_k:   rl c
        jr nc,sd_k1
        ld (hl),$FE
sd_k1:  inc hl
        djnz sd_k
        pop bc
        pop hl
        ret
sp_ab:  pop bc
        scf
        ret
sp_poll: ld a,(spF)         ; NZ = a key is down (and may stop it)
        dec a
        ret z
        ld a,(LATCH)
        or $C0
        inc a
        ret

st_at:  ld a,(stany)        ; style of the cell crow / ccol, D = row flags: A, Z = none
        and a
        ret z
        ld a,d
        and 1
        ret z
        push bc
        push hl
        ld a,(crow)
        add a,a
        add a,a
        ld l,a
        ld a,(ccol)
        ld b,a
        rrca
        rrca
        rrca
        and 3
        or l
        ld l,a
        ld h,STY/256
        ld a,b
        and 7
        inc a
        ld b,a
        ld c,(hl)
        set 6,l
        ld h,(hl)
sa_b:   rlc c
        rlc h
        djnz sa_b
        ld a,h
        add a,a
        xor c
        and 2
        xor c
        and 3
        pop hl
        pop bc
        ret

; ---- called every frame while no key is down
st_idle: ld a,(lastidx)
        inc a
        ret nz
        ld a,(stdirty)
        or a
        jr z,si_s
        dec a               ; text styles: a pause first (12 frames), so the orange
        jr z,si_0           ; doesn't come and go while typing
        ld b,a
        ld a,(dstyle)
        cp 2
        jr nc,si_0
        ld a,b
        ld (stdirty),a
        ret
si_0:   xor a
        ld (spF),a
        call st_pass
        ret c
        xor a
        ld (stdirty),a
        call flush
si_s:   ld a,(dstyle)
        cp 2
        ret nc
        ld a,(stany)
        or a
        ret z
        ld a,(splon)
        or a
        ret z

        ld a,(splld)        ; the code for it (ovl_split.asm): kept in the part of
        or a                ; the video RAM the text modes don't show, from the card
        jr nz,si_go         ; once after the display was set
        inc a
        ld (splld),a
        ld a,12
        call ovl_run
        ld a,1
        ld (edmode),a
        ld (stdirty),a
        ret
si_go:  dec a
        ret z               ; (it couldn't be loaded)
        ld a,(clipbank)     ; a big small clipboard is in the way
        or a
        jr nz,si_1
        ld a,(cliplen+1)
        cp (SPLA-CLIPF)/256
        ret nc
si_1:   ld hl,VRAM+512      ; (in the top border: no snow)
        ld de,SPLA
        ld bc,SPLN
        ldir
        jp SPLA

; ---- menu: BOLD / UNDERLINE put marks round the marked block, ORANGE STYLES on / off
c_sty:  cp K_SPLT
        jr z,cs_spl
        ld c,'*'
        cp K_BOLD
        jr z,cs_b
        ld c,'_'
cs_b:   ld a,(selon)
        dec a
        ld hl,m_nomark
        jp nz,set_msg
        push bc
        call un_seal
        call sel_range
        pop bc
        ret z
        push hl
        push bc
        ex de,hl
        call gap_to
        pop bc
        push bc
        ld a,c
        call ins_char
        ld a,$80            ; one undo step
        ld (ujoin),a
        pop bc
        pop hl
        push bc
        call gap_to
        pop bc
        ld a,c
        call ins_char
        call un_endg
        xor a
        ld (selon),a
        jp reset_goal
cs_spl: ld a,(splon)
        xor 1
        ld (splon),a
        ld hl,m_spon
        jr nz,cs_m
        ld hl,m_spoff
cs_m:   jp set_msg
m_spon: db "ORANGE STYLES ON",0
m_spoff: db "ORANGE STYLES OFF",0
