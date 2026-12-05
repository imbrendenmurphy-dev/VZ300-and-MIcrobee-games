; stage.asm - the stage card, a stage from start to end, what is drawn, the bars
playstage:  call stagesetup
            ld ix,hero
            ld (ix+FX),10 : ld (ix+FST),ST_UP : ld (ix+FFR),F_STAND : ld (ix+FDIR),1
            ld (ix+FBLIM),HXMIN : ld (ix+FREG),0 : ld (ix+FWC),0 : ld (ix+FFEINT),0 : ld (ix+FDMG),0
            ld a,4 : ld (hvx),a
            ld a,(diff) : ld e,a : ld d,0
            ld hl,dif_hp : add hl,de : ld a,(hl) : ld (ix+FHP),a : ld (ix+FMAX),a
            ld hl,dif_reg : add hl,de : ld a,(hl) : ld (ix+FRRATE),a
            call drawhud : call display_off : call tiles_show : call full_view
            call render : call spr_now : call display_on
            call stage_tune
            xor a : ld (fields),a
.loop:      call gametick
            call dosound
            call render_a
            call field
            call render_b
            ld a,(huddirty) : or a : call nz,drawhud
            call field
            ld a,(stagedone) : or a : jr z,.loop
            jp m_stop
dif_hp:     db 16,12,10
dif_reg:    db 50,80,140
dif_cool:   db 6,0,$FD
; field: one field: the voices, then the screen in the blanking
field:      call field_prep
            call aud_tick
            call wait_vb
            jp present

stagesetup: ld hl,vars0 : ld de,vars0+1 : ld bc,vars0_end-vars0-1 : ld (hl),0 : ldir
            xor a : ld (scrollpos),a : ld (dl_on),a : ld (fl_state),a : ld (fl_hold),a
            ld hl,stage_tab : ld a,(stage) : ld b,a : ld de,ST_LEN
            jr .d
.m:         add hl,de
.d:         djnz .m
            ld de,m_na : ld bc,5 : ldir                             ; moving characters, pictures, rounds, floor split, colour
            ld a,(hl) : ld (ptype),a : inc hl
            ld e,(hl) : inc hl : ld d,(hl) : inc hl : ld (evptr),de
            ld e,(hl) : inc hl : ld d,(hl) : inc hl : ld (levels),de
            ld e,(hl) : inc hl : ld d,(hl) : ld (stmus),de
            xor a : ld (m_frame),a : ld (m_phase),a : inc a : ld (m_wait),a : ld (huddirty),a : ld (herovis),a
            ld a,20 : ld (rockt),a
            ld b,8 : ld ix,parts
.p:         push bc : call rnd : and 127 : cp 80 : jr c,.x
            sub 60
.x:         ld (ix+0),a : call rnd : and 63 : add a,24 : ld (ix+1),a : call rnd : ld (ix+2),a
            ld bc,3 : add ix,bc : pop bc : djnz .p
            ret

; ---------------------------------------------------------------------
; the stage card: the name, the opponent, a hint; loads the stage meanwhile; then its story picture
stagecard:  ld a,(demo) : or a : jr nz,.quiet
            call page
            ld a,(stage) : add a,'0' : ld (stage_n),a
            ld a,SALMON : ld (pen),a : ld hl,stage_txt : ld d,2 : call centre : call printat
            ld a,(stage) : call cardptr
            push hl : ld e,(hl) : inc hl : ld d,(hl) : ex de,hl
            ld a,YELLOW : ld (pen),a : ld d,4 : call centre : call printat
            pop hl : inc hl : inc hl : push hl : ld e,(hl) : inc hl : ld d,(hl) : ex de,hl
            ld a,CYAN : ld (pen),a : ld d,23 : call centre : call printat
            pop hl : inc hl : inc hl : ld e,(hl) : inc hl : ld d,(hl) : ex de,hl
            ld a,WHITE : ld (pen),a : ld d,20 : call centre : call printat
            call display_on
            ld hl,mus_stage : call m_play
            call load_foes
            call blank_view : call spr_begin
            ld a,BF0 : ld (d_port),a : ld a,16 : ld (d_x),a : ld hl,-160 : ld (d_y),hl : ld a,F_FIGHT1 : call draw_frame
            call spr_end : call display_off : call spr_now : call display_on
            jr .w
.quiet:     call load_foes
.w:         ld a,(stage) : add a,a : add a,STG_W1-2 : ld c,BW : call load_asset
            ld a,(demo) : or a : jr nz,.t
.j:         call idle_field : call m_busy : jr nz,.j
            ld bc,60 : call wait_key
            ld a,(stage) : cp 3 : ld hl,kuro_txt : ld a,PIC_KURO : jr z,.cut
            ld a,(stage) : cp 6 : ld hl,cage_txt : ld a,PIC_CAGE : jr nz,.t
.cut:       call scene
.t:         ld a,(stage) : add a,a : add a,STG_T1-2 : ld c,BT : jp load_asset
cardptr:    dec a : add a,a : ld e,a : add a,a : add a,e : ld e,a : ld d,0 : ld hl,cardtab : add hl,de : ret
load_foes:  ld hl,foe_tab : ld a,(stage) : dec a : add a,a : ld e,a : ld d,0 : add hl,de
            ld a,(hl) : push hl : push af : ld c,BF0 : call load_asset : pop af : inc a : ld c,BF1 : call load_asset
            pop hl : ld a,(hl) : inc hl : cp (hl) : ret z
            ld a,(hl) : push af : ld c,BG0 : call load_asset : pop af : inc a : ld c,BG1 : jp load_asset

; ---------------------------------------------------------------------
; render: the list of what to draw; only if it has changed and the last lot is on the screen, draw it
render:     call render_a
render_b:   ld a,(dr_pend) : or a : ret z                           ; the second half: Ren and what is in front of him
            xor a : ld (dr_pend),a
            ld a,(dl_split) : ld b,a : ld a,(dl_n) : sub b : jr z,.end
            ld b,a : ld hl,(dr_ptr) : call draw_list
.end:       jp spr_end
render_a:   call glide                                              ; the first half: what is behind him
            ld a,(sstate) : or a : ret nz
            call dlist
            ld hl,dl_n : ld de,dl_on : ld b,85                      ; the same as last time?
.c:         ld a,(de) : cp (hl) : jr nz,.draw
            inc hl : inc de : djnz .c
            ret
.draw:      ld hl,dl_n : ld de,dl_on : ld bc,85 : ldir
            call spr_begin
            ld a,1 : ld (dr_pend),a
            ld hl,dl_new : ld a,(dl_split) : or a : jr z,.e
            ld b,a : call draw_list
.e:         ld (dr_ptr),hl : ret
draw_list:  push bc
            ld a,(hl) : inc hl : ld (d_port),a
            ld c,(hl) : inc hl
            ld a,(hl) : inc hl : ld (d_x),a
            ld e,(hl) : inc hl : ld d,(hl) : inc hl : ld (d_y),de
            inc hl : push hl : ld a,c : call draw_frame : pop hl
            pop bc : djnz draw_list
            ret
dr_pend:    db 0
dr_ptr:     dw 0
dl_split:   db 0

; glide: where they are drawn follows where the rules say they are, 4 pixels a tick or more
glide:      ld hl,spk_t : ld a,(hl) : or a : jr z,.h
            dec (hl)
.h:         ld a,(hero+FX) : sub 8 : add a,a : ld hl,hvx : call .to
            ld a,(epresent) : or a : ret z
            call enemy_w : ld hl,evx
.to:        sub (hl) : ret z                                        ; A = how far to go
            jp m,.neg
            cp 4 : jr c,.one
            srl a : jr .add
.one:       ld a,1
.add:       add a,(hl) : ld (hl),a : ret
.neg:       cp -3 : jr nc,.m1
            sra a : jr .add
.m1:        ld a,-1 : jr .add
enemy_w:    ld a,(scrollpos) : ld b,a : ld a,(enemy+FX) : sub 8 : add a,b : add a,a : ret
enemy_at:   push bc : call enemy_w : ld (evx),a : pop bc : ret

; dadd: set A (0 Ren and the small things, 1, 2 the opponents), frame C, B = across in units of 4 pixels (signed), HL = down, cells * 40
dadd:       ld e,a : ld a,(dl_n) : cp 14 : ret nc
            inc a : ld (dl_n),a
            ld a,e : add a,a : ld e,a : ld a,b : and 1 : or e : ld e,a : ld d,0
            push hl : ld hl,ports : add hl,de : ld a,(hl) : pop de
            ld hl,(dl_ptr) : ld (hl),a : inc hl : ld (hl),c : inc hl : ld a,b : sra a : ld (hl),a : inc hl
            ld (hl),e : inc hl : ld (hl),d : inc hl : inc hl
            ld (dl_ptr),hl : ret
ports:      db BH0,BH1,BF0,BF1,BG0,BG1
dl_ptr:     dw 0
dview:      db 0
dlist:      ld hl,dl_new : ld (dl_ptr),hl : ld d,h : ld e,l : inc de : ld bc,83 : ld (hl),0 : ldir
            xor a : ld (dl_n),a
            ld hl,(dpos) : srl h : rr l : ld a,l : ld (dview),a     ; the view in units of 4 pixels
            call .parts
            ld a,(rockst) : or a : jr z,.nosh
            cp 3 : jr z,.nosh
            call rock_x : jr nc,.nosh
            ld c,28 : ld hl,22*40 : xor a : call dadd
.nosh:      ld a,(epresent) : or a : jr z,.ne
            ld a,(fadecnt) : or a : jr z,.ed
            cp 20 : jr nc,.ed
            ld a,(tick) : rra : jr c,.ne
.ed:        ld a,(dview) : ld b,a : ld a,(evx) : sub b : ld b,a
            ld a,(enemy+FFR) : ld c,a
            ld hl,0 : ld a,(enemy+FST) : cp ST_LEAP : jr nz,.gr
            ld hl,-80
.gr:        ld a,(enemy+FGFX) : inc a : call dadd
.ne:        ld a,(dl_n) : ld (dl_split),a
            ld a,(herovis) : or a : jr z,.nh
            ld a,(hvx) : ld b,a : ld a,(hero+FFR) : ld c,a
            ld a,(hfacing) : or a : jr z,.hr
            ld a,c : cp 5 : jr nc,.hr
            add a,21 : ld c,a
.hr:        ld hl,0 : xor a : call dadd
.nh:        ld a,(rockst) : cp 2 : jr c,.nr
            call rock_x : jr nc,.nr
            ld a,(rockst) : cp 3 : ld c,27 : ld a,20 : jr z,.rk
            dec c : ld a,(rocky) : add a,4
.rk:        call m40 : xor a : call dadd
.nr:        ld a,(spk_t) : or a : ret z
            ld c,30 : cp 3 : jr nc,.sp
            dec c
.sp:        ld a,(spk_x) : ld b,a : ld a,(spk_row) : call m40 : xor a : jp dadd
.parts:     ld a,(ptype) : or a : ret z
            dec a : add a,a : add a,a : add a,31 : ld (.pf+1),a
            ld ix,parts : ld b,8
.pl:        push bc : ld b,(ix+0) : ld a,(ix+1) : ld e,a : and 3
.pf:        add a,0 : ld c,a : ld a,e : srl a : srl a : call m40 : xor a : call dadd
            ld bc,3 : add ix,bc : pop bc : djnz .pl
            ret
rock_x:     ld a,(dview) : ld b,a : ld a,(rockx) : sub 8 : add a,a : sub b : ld b,a : cp 80 : ret
m40:        ld l,a : ld h,0 : add hl,hl : add hl,hl : add hl,hl : ld d,h : ld e,l : add hl,hl : add hl,hl : add hl,de : ret

; partupd: petals and leaves drift down, embers rise.  x in units of 4 pixels, y of 2
partupd:    ld a,(ptype) : or a : ret z
            ld ix,parts : ld b,8
.l:         push bc
            inc (ix+2) : ld a,(ix+2) : and 3 : jr nz,.nx
            ld a,(ptype) : cp 3 : jr z,.ember
            inc (ix+1) : bit 2,(ix+2) : jr z,.y
            dec (ix+0) : jp p,.y
            ld (ix+0),79
.y:         ld a,(ix+1) : cp 90 : jr c,.nx
            ld (ix+1),24 : jr .newx
.ember:     dec (ix+1) : ld a,(ix+1) : cp 24 : jr nc,.jit
            ld (ix+1),88
.newx:      call rnd : and 63 : add a,8 : ld (ix+0),a : jr .nx
.jit:       call rnd : and 3 : jr nz,.nx
            call rnd : and 2 : dec a : add a,(ix+0) : cp 80 : jr nc,.nx
            ld (ix+0),a
.nx:        ld bc,3 : add ix,bc : pop bc : djnz .l
            ret

; flashit: A ticks of black on white.  spark: where IX has just hit IY
flashit:    push af : add a,a : dec a : ld (fl_hold),a : ld a,(fl_state) : or a : jr nz,.x
            inc a : ld (fl_state),a
.x:         pop af : ret
spark:      push bc : push hl
            ld a,5 : ld (spk_t),a
            ld c,(ix+FHG) : ld b,0 : ld hl,.rows : add hl,bc : ld a,(hl) : ld (spk_row),a
            ld a,(iy+FX) : sub 8 : ld b,2 : bit 7,(iy+FDIR) : jr z,.h
            inc b
.h:         add a,b : add a,a : ld (spk_x),a
            pop hl : pop bc : ret
.rows:      db 12,14,17

; ---------------------------------------------------------------------
; drawhud: rows 25 and 26, to a buffer the engine sends on
drawhud:    xor a : ld (huddirty),a
            ld hl,HUDC : ld de,HUDC+1 : ld bc,79 : ld (hl),$C0 : ldir
            ld hl,HUDL : ld de,HUDL+1 : ld bc,79 : ld (hl),YELLOW : ldir
            ld ix,hero : call pips : ld a,c : ld (barmax),a : ld a,b : cp 4 : ld c,SALMON : jr c,.lo
            ld c,LIME
.lo:        ld hl,HUDC+1 : ld de,1 : call bar
            ld hl,ren_txt : ld de,HUDC+41 : ld c,WHITE : call hudstr
            ld a,(epresent) : or a : jr z,.e
            ld a,(enemy+FST) : cp ST_WAIT : jr z,.e
            ld ix,enemy : call pips : ld a,c : ld (barmax),a : ld c,PINK : ld hl,HUDC+38 : ld de,-1 : call bar
            ld a,(stage) : dec a : add a,a : ld e,a : ld a,(enemy+FGFX) : or e : add a,a : ld e,a : ld d,0
            ld hl,foe_names : add hl,de : ld e,(hl) : inc hl : ld d,(hl) : ex de,hl
            push hl : ld de,HUDC+79 : call hudlen : pop hl : ld c,WHITE : call hudstr
.e:         ld a,(demo) : or a : jr z,.sc
            ld hl,demo_txt : ld de,HUDC+58 : ld c,SALMON : call hudstr
.sc:        ld hl,(score) : ld de,HUDC+17 : call num5
            ld hl,HUDC+17 : ld b,5
.s:         ld a,(hl) : add a,$A0 : ld (hl),a : inc hl : djnz .s
hud_go:     ld a,1 : ld (hud_dirty),a : ret
hudlen:     ld a,(hl) : or a : ret z
            inc hl : dec de : jr hudlen
hudstr:     ld a,(hl) : or a : ret z
            add a,$A0 : ld (de),a : push hl : ld hl,80 : add hl,de : ld (hl),c : pop hl : inc hl : inc de : jr hudstr
pips:       ld a,(ix+FMAX) : cp 13 : ld c,a : ld a,(ix+FHP) : jr c,.n   ; IX -> B points of C (12 at most)
            inc a : srl a : srl c
.n:         ld b,a : ret
bar:        push af : ld a,(barmax) : ld (.m+1),a : ld a,0              ; C colour, B points of (barmax), HL, DE step
.l:         push af
.m:         cp 0 : ld a,$C0 : jr nc,.f
            ld a,'#'+$A0 : dec b : jp p,.f
            ld b,0 : ld a,'$'+$A0
.f:         ld (hl),a : push hl : push de : ld de,80 : add hl,de : ld (hl),c : pop de : pop hl
            add hl,de : pop af : inc a : cp 12 : jr nz,.l
            pop af : ret
barmax:     db 0
hud_msg:    push hl : ld hl,HUDC : ld de,HUDC+1 : ld bc,79 : ld (hl),$C0 : ldir : pop hl      ; HL = a line for the bottom
            ld de,HUDC+47 : ld c,YELLOW : call hudstr
            jr hud_go
