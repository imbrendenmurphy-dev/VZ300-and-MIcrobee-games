; ===========================================================================
;  ovl_saveas.asm (0.9) - overlay slot 10: the SAVE AS name prompt (moved out of
;  the main program to make room for the hi-res display).  Sets fname / named
;  and ovok = 1; c_saveas (ui.asm) then calls save_doc.  Cancelled: ovok = 0.
; ===========================================================================
        include "mainsym.inc"
        org OVLA
        dw 0                ; build id (build.py)
zn_go:          call prefill
        call input_name
        jr nc,zn_1
zn_x:   xor a               ; cancelled: ovok stays 0
        ret
zn_1:
        ld hl,PNAME
        call cwd_find
        jr c,csa_new        ; no such file yet
        ld a,(named)
        or a
        jr z,csa_ask
        ld hl,PNAME         ; the same file we are editing: just save
        ld de,fname
        ld b,11
csa_c:  ld a,(de)
        cp (hl)
        jr nz,csa_ask
        inc hl
        inc de
        djnz csa_c
        jr csa_new
csa_ask: ld hl,m_replace
        call ask_yn
        cp 'Y'
        jr nz,zn_x
csa_new: ld hl,PNAME
        ld de,fname
        ld bc,11
        ldir
        ld a,1
        ld (named),a
        ld a,1              ; fname / named set: c_saveas saves
        ld (ovok),a
        xor a
        ret

prefill:                    ; INBUF = current name (or empty)
        xor a
        ld (inlen),a
        ld a,(named)
        or a
        ret z
        ld hl,fname
        ld de,INBUF
        call put83
        ld a,e
        sub INBUF&255
        ld (inlen),a
        ret

; ---- type a file name.  NC = PNAME holds a valid 8.3 name
input_name:
        xor a
        ld (edmode),a
in_drw: call clr_title
        ld hl,s_saveas
        ld de,SCR
        call puts
        ld hl,INBUF
        ld a,(inlen)
        or a
        jr z,in_cur
        ld c,a
        ld b,0
        ldir
in_cur: ld a,' '+128
        ld (de),a
        call flush
in_k:   call waitkey
        cp K_QUIT
        jr z,in_esc
        cp K_RET
        jr z,in_ok
        cp K_BS
        jr z,in_bs
        cp 32
        jr c,in_k
        cp 127
        jr nc,in_k
        cp 'a'
        jr c,in_u
        cp 'z'+1
        jr nc,in_u
        sub 32
in_u:   call validch
        jr c,in_k
        ld c,a
        ld a,(inlen)
        cp 12
        jr nc,in_k
        ld e,a
        ld d,0
        ld hl,INBUF
        add hl,de
        ld (hl),c
        inc a
        ld (inlen),a
        jr in_drw
in_bs:  ld a,(inlen)
        or a
        jr z,in_k
        dec a
        ld (inlen),a
        jr in_drw
in_esc: ld a,1
        ld (waitrel),a
        scf
        ret
in_ok:  ld a,1
        ld (waitrel),a
        call parse_name
        ret nc
        ld hl,m_badname
        call set_msg
        scf
        ret

validch:                    ; NC if A can go in a file name
        cp 'A'
        jr c,vc_1
        cp 'Z'+1
        ccf
        ret nc
vc_1:   cp '0'
        jr c,vc_2
        cp '9'+1
        ccf
        ret nc
vc_2:   ld hl,s_namechr
        ld b,a
vc_l:   ld a,(hl)
        or a
        jr z,vc_no
        cp b
        ld a,b
        ret z
        inc hl
        jr vc_l
vc_no:  ld a,b
        scf
        ret

parse_name:                 ; INBUF -> PNAME (no extension = .TXT); C = bad
        ld hl,PNAME
        ld de,PNAME+1
        ld bc,10
        ld (hl),' '
        ldir
        ld a,(inlen)
        ld c,a
        or a
        jr z,pn_bad
        ld hl,INBUF
        ld de,PNAME
        ld b,0
pn_n:   ld a,c
        or a
        jr z,pn_noext
        ld a,(hl)
        inc hl
        dec c
        cp '.'
        jr z,pn_dot
        ld (de),a
        inc de
        inc b
        ld a,b
        cp 9
        jr nc,pn_bad
        jr pn_n
pn_dot: ld a,b
        or a
        jr z,pn_bad
        ld de,PNAME+8
        ld b,0
pn_e:   ld a,c
        or a
        jr z,pn_ende
        ld a,(hl)
        inc hl
        dec c
        cp '.'
        jr z,pn_bad
        ld (de),a
        inc de
        inc b
        ld a,b
        cp 4
        jr nc,pn_bad
        jr pn_e
pn_ende: ld a,b
        or a
        jr nz,pn_ok
        jr pn_def
pn_noext: ld a,b
        or a
        jr z,pn_bad
pn_def: ld hl,s_txt
        ld de,PNAME+8
        ld bc,3
        ldir
pn_ok:  or a
        ret
pn_bad: scf
        ret


s_saveas: db "SAVE AS: ",0
s_namechr: db "$%'-_@~`!(){}^#&.",0
m_replace: db "REPLACE FILE? Y/N",0
