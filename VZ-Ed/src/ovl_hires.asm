; ===========================================================================
;  ovl_hires.asm (0.9) - overlay slot 11: switching to the hi-res display style
;  (3) on a VZ with a 256 x 192 mod (hires = 1 Australian, 2 German, found at
;  start-up).  The 8 x 8 font (hfont.inc, from hfont.py) goes into the mod's
;  fourth 2K video page, which the display never shows; hr_cell (vzed.asm)
;  reads it from there.
; ===========================================================================
        include "mainsym.inc"
        org OVLA
        dw 0                ; build id (build.py)
zq_go:  ld a,3
        call hr_page
        ld hl,zq_font
        ld de,VRAM
        ld bc,768
        ldir
        xor a
        call hr_page
        ld a,3
        ld (dstyle),a
        call set_display
        ld hl,zq_msg
        ld de,msgbuf
        ld bc,12
        ldir
        ld hl,msgbuf
        call set_msg
        xor a
        ret
zq_msg: db "HI-RES MODE",0
zq_font:
        include "hfont.inc"
