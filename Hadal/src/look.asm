            exx
            ld c,(hl)
            ld a,(bc)
            ld (de),a
            inc b
            ld a,(bc)
            dec b
            ex (sp),hl              ; (38 T)
            ex (sp),hl
            nop
            inc l
            ld (de),a
            call z,rnext
            exx
