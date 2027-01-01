; ---------------------------------------------------------------- a moment that fills the screen (tools/moments.py): part of every table's own code.
; HL = its film, B = pictures, A = the sound it begins with, D, E = with so many pictures left, sound E (D = 0: none).  The ball is where it will be afterwards: the view goes there at once
moment:     push de
            push af
            ld c,0
            call film
            pop af
            call sfx
            pop de
            ld a,d
            ld (filmcue),a
            ld a,e
            ld (filmcue+1),a
            ld hl,(px)
            ld (camx),hl
            ld hl,(py)
            ld (camy),hl
            ld hl,0
            ld (cvx),hl
            ld (cvy),hl
            ret
