; front.asm - the title, the story, the results, the Hall of Masters, the ending, the words
titlescr:   ; -> NZ to start a game, Z to go on with the show
            ld a,PIC_TITLE : ld hl,title_txt : call picpage
            ld hl,mus_title : call m_play
            call wait_up : call titleopts
            ld bc,1500
.w:         push bc : call idle_field : call read_keys : pop bc
            ld a,(k_new) : or a : jr nz,.key
            dec bc : ld a,b : or c : jr nz,.w
            ret
.key:       ld e,a
            and KN_ESC : jp nz,quit_dos
            ld a,e : and KN_FIRE : ret nz
            bit 3,e : jr z,.k1
            ld a,(diff) : inc a : cp 3 : jr c,.d1
            xor a
.d1:        ld (diff),a
.k1:        bit 4,e : jr z,.k2
            ld hl,music_vol : ld a,(hl) : xor 1 : ld (hl),a
.k2:        bit 5,e : jr z,.k3
            ld hl,sfx_vol : ld a,(hl) : xor 1 : ld (hl),a
.k3:        bit 6,e : jr z,.k4
            ld a,(startstage) : ld hl,maxstage : cp (hl) : jr c,.s1
            xor a
.s1:        inc a : ld (startstage),a
.k4:        call titleopts : ld bc,1500 : jr .w
titleopts:  ld a,(startstage) : add a,'0' : ld (stg_n),a
            call wait_vb
            ld a,CYAN : ld (pen),a
            ld a,(diff) : ld e,a : add a,a : add a,a : add a,a : add a,e : ld e,a : ld d,0
            ld hl,diff_txt : add hl,de : ld de,24*256+2 : call printat
            ld hl,mus_on : ld a,(music_vol) : or a : jr nz,.m
            ld hl,mus_off
.m:         ld de,24*256+12 : call printat
            ld hl,fx_on : ld a,(sfx_vol) : or a : jr nz,.f
            ld hl,fx_off
.f:         ld de,24*256+23 : call printat
            ld hl,stg_txt : ld de,24*256+31 : jp printat

opening:    ld a,PIC_OPEN : ld hl,open_txt : call scene : ret nz        ; -> NZ if a key skipped it
            ld a,PIC_FORT : ld hl,fort_txt : call scene : ret nz
            ld a,PIC_ASHES : ld hl,ashes_txt : call scene : ret nz
            ld a,PIC_ROAD : ld hl,road_txt : jp scene

results:    ld a,(stage) : add a,'0' : ld (clr_n),a
            ld a,(sretry) : or a : ld hl,0 : jr nz,.nb
            ld a,(stage) : ld b,a : ld de,300
.m:         add hl,de : djnz .m
.nb:        push hl : ld de,(score) : add hl,de : ld (score),hl : pop hl
            ld de,res_b+12 : call num5
            ld a,(skos) : ld hl,res_k+15 : call num2
            ld a,(sclean) : ld hl,res_c+15 : call num2
            ld a,(sretry) : ld hl,res_r+15 : call num2
            ld hl,(score) : ld de,res_s+12 : call num5
            call page : ld hl,res_txt : call printlines
            call blank_view : call spr_begin
            ld a,BH0 : ld (d_port),a : ld a,16 : ld (d_x),a : ld hl,-400 : ld (d_y),hl : ld a,F_BOW : call draw_frame
            call spr_end : call spr_now : call display_on
            ld hl,mus_clear : call m_play
            call wait_up : ld bc,500 : jp wait_key

hiscr:      ; -> NZ if a key ended it
            ld a,PIC_HI : ld c,BT : call load_asset : call display_off : call pic_show
            ld hl,hall_txt : call printlines
            ld ix,hitab : ld d,14 : ld b,5 : ld c,'1'
.l:         push bc : push de
            ld a,c : ld (hiline),a
            ld a,(ix+0) : ld (hiline+4),a : ld a,(ix+1) : ld (hiline+5),a : ld a,(ix+2) : ld (hiline+6),a
            ld l,(ix+3) : ld h,(ix+4) : ld de,hiline+12 : call num5
            pop de : push de
            ld a,WHITE : ld (pen),a : ld hl,hiline : ld e,11 : call printat
            pop de : inc d : inc d
            ld bc,5 : add ix,bc : pop bc : inc c : djnz .l
            ld a,$80 : out (P_VID),a                                ; the frame round the table
            ld a,'&'+$A0 : call frame_go
            ld a,$90 : out (P_VID),a : ld a,13 : call frame_go
            ld a,$80 : out (P_VID),a
            xor a : call frame_col : call display_on : call wait_up
            ld bc,500
.w:         push bc : call idle_field
            pop bc : push bc : ld a,c : and 3 : jr nz,.nc
            ld a,c : rrca : rrca : call frame_col
.nc:        call read_keys : pop bc
            ld a,(k_new) : and KN_FIRE : ret nz
            dec bc : ld a,b : or c : jr nz,.w
            ret
frame_go:   ld hl,$F000+440 : ld b,40 : call .run : ld hl,$F000+1040 : ld b,40 : call .run
            ld hl,$F000+480 : ld b,14 : ld de,39
.s:         ld (hl),a : add hl,de : ld (hl),a : inc hl : djnz .s
            ret
.run:       ld (hl),a : inc hl : djnz .run
            ret
frame_col:  and 7 : ld c,a : ld a,$40 : out (P_COL),a               ; marching colours
            ld hl,$F800+440 : ld b,40 : call .run : ld hl,$F800+1040 : ld b,40 : call .run
            ld hl,$F800+480 : ld b,14
.s:         call .col : ld (hl),a : ld de,39 : add hl,de : ld (hl),a : inc hl : djnz .s
            xor a : out (P_COL),a : ret
.run:       call .col : ld (hl),a : inc hl : djnz .run
            ret
.col:       inc c : push hl : ld a,c : and 7 : ld e,a : ld d,0 : ld hl,.tab : add hl,de : ld a,(hl) : pop hl : ret
.tab:       db SALMON,SALMON,YELLOW,YELLOW,LIME,LIME,CYAN,CYAN

hientry:    ; the score into the table, if it earns a place
            ld ix,hitab : ld b,0
.f:         ld l,(ix+3) : ld h,(ix+4) : ld de,(score)
            or a : sbc hl,de : jr c,.found
            ld de,5 : add ix,de : inc b : ld a,b : cp 5 : jr nz,.f
            ret
.found:     ld a,4 : sub b : jr z,.ins                               ; the ones below it down a place
            ld c,a : add a,a : add a,a : add a,c : ld c,a : ld b,0
            ld hl,hitab+19 : ld de,hitab+24 : lddr
.ins:       ld a,'A' : ld (ix+0),a : ld (ix+1),a : ld (ix+2),a
            ld hl,(score) : ld (ix+3),l : ld (ix+4),h
            push ix : call page : ld hl,name_txt : call printlines : call display_on : call wait_up : pop ix
            xor a : ld (tmpcnt),a
.ed:        push ix : pop hl : ld a,(tmpcnt) : ld e,a : ld d,0 : add hl,de : ld (namep),hl
.ch:        push ix : call wait_vb : ld a,YELLOW : call .show : pop ix
            ld b,6
.p:         push bc : push ix : call idle_field : call read_keys : pop ix : pop bc
            ld a,(k_new) : and KN_FIRE : jr nz,.next
            ld a,(k_new) : and KN_L|KN_R : jr nz,.mv
            djnz .p
            ld a,(k_now)
.mv:        ld hl,(namep) : bit 2,a : jr nz,.up
            bit 1,a : jr z,.ch
            dec (hl) : ld a,(hl) : cp 'A' : jr nc,.ch
            ld (hl),'Z' : jr .ch
.up:        inc (hl) : ld a,(hl) : cp 'Z'+1 : jr c,.ch
            ld (hl),'A' : jr .ch
.next:      push ix : call wait_vb : ld a,WHITE : call .show : call wait_up : pop ix
            ld a,(tmpcnt) : inc a : ld (tmpcnt),a : cp 3 : jr nz,.ed
            jp hiscr
.show:      ld (pen),a : ld hl,(namep) : ld a,(hl) : ld (onech),a
            ld a,(tmpcnt) : add a,a : add a,17 : ld e,a : ld d,14 : ld hl,onech : jp printat
namep:      dw 0
onech:      db "A",0

ending:     ld hl,mus_end : call m_play
            ld a,PIC_END : ld hl,end_txt : call scene
            ld hl,casttab : ld b,7
.cast:      push bc : push hl
            ld a,(hl) : ld c,BF0 : call load_asset
            call page : pop hl : push hl : inc hl : ld e,(hl) : inc hl : ld d,(hl) : ex de,hl
            ld a,YELLOW : ld (pen),a : ld d,20 : call centre : call printat
            call blank_view : call spr_begin
            ld a,BF0 : ld (d_port),a : ld a,16 : ld (d_x),a : ld hl,-200 : ld (d_y),hl : ld a,F_FIGHT1 : call draw_frame
            call spr_end : call spr_now : call display_on
            ld bc,130 : call wait_key
            pop hl : inc hl : inc hl : inc hl : pop bc : djnz .cast
            ld hl,credit_txt : call textscr
            jp m_stop

rundemo:    ld a,1 : ld (stage),a : ld (demo),a
            call m_stop : call stagecard : call playstage
            xor a : ld (demo),a : ret

; ---------------------------------------------------------------------
;  The words.  Column (40 = in the middle), row, colour
ld_txt:     db 40,12,YELLOW,"TIGER GATE",0, 40,14,WHITE,"LOADING",0, 255
ld_txt2:    db 40,22,WHITE,"LOADING",0, 40,26,SALMON,"VIBED BY BPM 2026",0, 255
bar_txt:    db "#",0
io_txt:     db 40,11,WHITE,"TIGER.DAT IS MISSING OR DAMAGED",0, 40,14,YELLOW,"PRESS SPACE",0, 255
title_txt:  db 40,22,WHITE,"PRESS SPACE OR FIRE",0, 40,26,SALMON,"VIBED BY BPM 2026",0, 255
diff_txt:   db "D:EASY  ",0, "D:NORMAL",0, "D:HARD  ",0
mus_on:     db "MUSIC:ON ",0
mus_off:    db "MUSIC:OFF",0
fx_on:      db "FX:ON ",0
fx_off:     db "FX:OFF",0
stg_txt:    db "STAGE:"
stg_n:      db "1",0
stage_txt:  db "STAGE "
stage_n:    db "1",0
defeat_txt: db "FIRE: RETRY DUEL    Q: QUIT",0
demo_txt:   db "DEMO",0
ren_txt:    db "REN",0
hall_txt:   db 40,12,SALMON,"HALL OF MASTERS",0, 255
hiline:     db "1.  AAA     00000",0
name_txt:   db 40,8,SALMON,"A NEW MASTER!",0, 40,20,CYAN,"M AND , CHANGE THE LETTER",0, 40,22,CYAN,"SPACE OR FIRE: NEXT",0, 255
cardtab:    dw n1,h1,e1, n2,h2,e2, n3,h3,e3, n4,h4,e4, n5,h5,c5b, n6,h6,e6
n1:         db "THE ROPE BRIDGE",0
h1:         db "KICKS REACH FURTHER THAN FISTS",0
n2:         db "THE OUTER COURT",0
h2:         db "STRIKE AS HE WINDS UP",0
n3:         db "THE LANTERN HALL",0
h3:         db "HE COUNTERS. LET HIM MOVE FIRST",0
n4:         db "THE CLIFF PATH",0
h4:         db "STOP WHEN A SHADOW FALLS",0
n5:         db "THE INNER GATE",0
h5:         db "THREE FOES. SAVE YOUR STRENGTH",0
n6:         db "THE TIGER THRONE",0
h6:         db "WATCH FOR HIS FEINTS",0
foe_names:  dw e1,e1, e2,e2, e3,e3, e4,e4, e2,e5, e6,e6
e1:         db "BRIDGE KEEPER",0
e2:         db "COURT GUARD",0
e3:         db "LANTERN MONK",0
e4:         db "CLIFF SCOUT",0
e5:         db "GATE ONI",0
e6:         db "KUROKAGE",0
c5b:        db "TWO GUARDS, THEN THE GATE ONI",0
open_txt:   db 40,20,YELLOW,"THREE PINES DOJO BURNS.",0, 40,22,YELLOW,"OLD MASTER HOSHI IS DRAGGED AWAY",0, 40,24,SALMON,"INTO THE NIGHT.",0, 255
fort_txt:   db 40,20,YELLOW,"KUROKAGE, LORD OF THE MOUNTAIN,",0, 40,22,YELLOW,"LOCKS HIS PRIZE IN THE FORTRESS",0, 40,24,SALMON,"BEYOND THE TIGER GATE.",0, 255
ashes_txt:  db 40,20,YELLOW,"AT DAWN REN WALKS THE ASHES.",0, 40,22,YELLOW,"HIS MASTER'S RED SASH LIES",0, 40,24,SALMON,"IN THE EMBERS. HE TIES IT ON.",0, 255
road_txt:   db 40,20,YELLOW,"ALONE AND BAREHANDED, THE LAST",0, 40,22,YELLOW,"STUDENT TAKES THE MOUNTAIN ROAD",0, 40,24,SALMON,"TO THE ROPE BRIDGE.",0, 255
kuro_txt:   db 40,20,YELLOW,"KUROKAGE: SO THE BOY CROSSED",0, 40,22,YELLOW,"MY COURT? LET THE LANTERN MONK",0, 40,24,SALMON,"TEACH HIM PATIENCE.",0, 255
cage_txt:   db 40,20,YELLOW,"MASTER HOSHI HANGS ABOVE THE",0, 40,22,YELLOW,"SUMMIT. KUROKAGE WAITS.",0, 40,24,SALMON,"NO MORE GUARDS. NO MORE TRICKS.",0, 255
end_txt:    db 40,20,YELLOW,"THE TIGER GATE STANDS OPEN.",0, 40,22,YELLOW,"REN WALKS HOME BESIDE HIS MASTER",0, 40,24,SALMON,"AND THREE PINES WILL RISE AGAIN.",0, 255
ctrl_txt:   db 40,1,SALMON,"THE WAY OF THE EMPTY HAND",0
            db 14,4,CYAN,"HIGH  MID  LOW",0, 5,6,WHITE,"PUNCH",0, 15,6,YELLOW,"Q     A    Z",0, 5,8,WHITE,"KICK",0, 15,8,YELLOW,"W     S    X",0
            db 5,11,WHITE,"M OR LEFT",0, 18,11,YELLOW,"BACK",0, 5,12,WHITE,", OR RIGHT",0, 18,12,YELLOW,"FORWARD: HOLD TO RUN",0
            db 5,13,WHITE,"N",0, 18,13,YELLOW,"GUARD",0, 5,14,WHITE,"B",0, 18,14,YELLOW,"BOW",0, 5,15,WHITE,"SPACE",0, 18,15,YELLOW,"FIGHTING STANCE",0
            db 5,18,CYAN,"JOYSTICK: FIRE PUNCHES, WITH",0, 5,19,CYAN,"FORWARD IT KICKS, WITH BACK IT",0, 5,20,CYAN,"GUARDS. UP AND DOWN AIM.",0
            db 40,23,SALMON,"HIT HIM AS HE WINDS UP: A COUNTER",0, 40,25,WHITE,"ON THE TITLE, ESC GOES TO CP/M",0, 255
credit_txt: db 40,5,SALMON,"TIGER GATE",0, 40,10,YELLOW,"VIBED BY BPM 2026",0, 40,14,WHITE,"FOR THE MICROBEE PREMIUM PLUS",0, 40,16,WHITE,"AND THE DICK SMITH VZ300",0, 40,21,CYAN,"THANK YOU FOR PLAYING",0, 255
casttab:    db FIG_HERO0 : dw c0 : db FIG_KEEPER0 : dw c1 : db FIG_GUARD0 : dw c2 : db FIG_MONK0 : dw c3
            db FIG_SCOUT0 : dw c4 : db FIG_ONI0 : dw c5 : db FIG_KURO0 : dw e6
c0:         db "REN, THE LAST STUDENT",0
c1:         db "THE BRIDGE KEEPERS",0
c2:         db "THE COURT GUARDS",0
c3:         db "THE LANTERN MONK",0
c4:         db "THE CLIFF SCOUT",0
c5:         db "THE GATE ONI",0
res_txt:    db 40,2,SALMON,"STAGE "
clr_n:      db "1 CLEAR",0, 11,14,WHITE
res_k:      db "FOES DEFEATED  00",0, 11,16,WHITE
res_c:      db "CLEAN WINS     00",0, 11,18,WHITE
res_r:      db "RETRIES        00",0, 11,20,CYAN
res_b:      db "BONUS       00000",0, 11,23,YELLOW
res_s:      db "SCORE       00000",0, 255
hidef:      db "BPM",$88,$13,"REN",$A0,$0F,"HSH",$B8,$0B,"KRK",$D0,$07,"ONI",$E8,$03
