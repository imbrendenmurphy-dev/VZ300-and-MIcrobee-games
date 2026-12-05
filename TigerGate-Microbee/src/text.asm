; text.asm - letters (bank 13, characters C0h on = ASCII 32 on), pages, pictures
; printat: E = column, D = row, HL = text, (pen) = colour.  With the picture on, only just after wait_vb.
printat:    push hl
            ld l,d : ld h,0 : add hl,hl : add hl,hl : add hl,hl : ld b,h : ld c,l : add hl,hl : add hl,hl : add hl,bc
            ld d,$F0 : add hl,de : ex de,hl : pop hl
            ld a,$80 : out (P_VID),a : push de : ld b,0
.c:         ld a,(hl) : or a : jr z,.ce
            add a,$A0 : ld (de),a : inc hl : inc de : inc b : jr .c
.ce:        inc hl : pop de : ld a,b : or a : ret z
            push hl : ex de,hl : ld c,b
            ld a,$90 : out (P_VID),a : push hl : ld a,13
.a:         ld (hl),a : inc hl : djnz .a
            pop hl : ld a,$80 : out (P_VID),a : ld a,$40 : out (P_COL),a
            set 3,h : ld b,c : ld a,(pen)
.p:         ld (hl),a : inc hl : djnz .p
            xor a : out (P_COL),a : pop hl : ret

; printlines: column (40 = in the middle), row, colour, "text", 0 ... 255
printlines: ld a,(hl) : cp 255 : ret z
            ld e,a : inc hl : ld d,(hl) : inc hl : ld a,(hl) : inc hl : ld (pen),a
            ld a,e : cp 40 : call z,centre
            call printat : jr printlines
centre:     push hl : ld e,40                       ; HL = text -> E = the column that puts it in the middle
.l:         ld a,(hl) : or a : jr z,.d
            dec e : inc hl : jr .l
.d:         srl e : pop hl : ret

; page: an empty black page, the picture off
page:       call display_off
            ld a,$80 : out (P_VID),a : ld a,$C0 : ld hl,$F000 : call .fill
            ld a,$90 : out (P_VID),a : ld a,13 : ld hl,$F000 : call .fill
            ld a,$80 : out (P_VID),a : ld a,$40 : out (P_COL),a : ld a,7 : ld hl,$F800 : call .fill
            xor a : out (P_COL),a : ret
.fill:      ld d,h : ld e,l : inc de : ld bc,1079 : ld (hl),a : ldir : ret

; picpage: A = picture, HL = its text: a page with both
picpage:    push hl : ld c,BT : call load_asset
            call display_off : call pic_show
            pop hl : call printlines
            jp display_on
scene:      call picpage                            ; -> NZ if a key ended it
            call wait_up : ld bc,400 : jp wait_key
textscr:    push hl : call page : pop hl : call printlines : call display_on
            call wait_up : ld bc,600 : jp wait_key

num2:       ld b,'0'-1                              ; A -> 2 digits at HL
.t:         inc b : sub 10 : jr nc,.t
            add a,10+'0' : ld (hl),b : inc hl : ld (hl),a : ret
num5:       ld bc,-10000 : call .d                  ; HL -> 5 digits at DE
            ld bc,-1000 : call .d : ld bc,-100 : call .d : ld bc,-10 : call .d
            ld a,l : add a,'0' : ld (de),a : ret
.d:         ld a,'0'-1
.l:         inc a : add hl,bc : jr c,.l
            sbc hl,bc : ld (de),a : inc de : ret
