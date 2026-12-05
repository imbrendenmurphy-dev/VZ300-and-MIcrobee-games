; =====================================================================
;  TIGER GATE - a martial arts adventure
;  Microbee Premium Plus (1 MB, 32K PCG), a CP/M program.  VIBED BY BPM 2026
;  From the VZ300 game.  " : " separates statements.
;
;  0100-7FFF  block 2: the game (this file)          8000-CDFF  block 0: engine.asm and its tables
;  Blocks from STORE on: everything packed.  BW the stage, BT its characters or a picture, then the fighters:
;  BH0 BH1 Ren, BF0 BF1 and BG0 BG1 the stage's opponents, each in two positions 4 pixels apart.
; =====================================================================
            org $100
            jp start
            include "defs.asm"
            include "../build/tables.inc"

start:      di
            ld sp,STACKTOP
            ld a,HOME : out (P_MEM),a
            ld hl,himg : ld de,HORG : ld bc,hcode_end-HORG : ldir       ; the engine to the upper 32K
            ld hl,hvars : ld de,hvars+1 : ld bc,hvars_end-hvars-1 : ld (hl),0 : ldir
            ld hl,vars_start : ld de,vars_start+1 : ld bc,vars_end-vars_start-1 : ld (hl),0 : ldir
            ld hl,$ACE1 : ld (seed),hl
            ld a,1 : ld (dispoff),a : ld (diff),a : ld (music_vol),a : ld (sfx_vol),a : ld (maxstage),a : ld (startstage),a
            ld (m_wait),a
            ld hl,hidef : ld de,hitab : ld bc,25 : ldir
            call video_init
            call engine_init
            call load_all
            ld a,FIG_HERO0 : ld c,BH0 : call load_asset : ld a,FIG_HERO1 : ld c,BH1 : call load_asset
            call load_save

attract:    call titlescr : jr nz,newgame
            call opening : jr nz,newgame
            ld hl,ctrl_txt : call textscr : jr nz,newgame
            call hiscr : jr nz,newgame
            call rundemo
            jr attract

newgame:    ld hl,0 : ld (score),hl
            xor a : ld (retries),a : ld (cleanw),a : ld (kos),a : ld (demo),a
            ld a,(startstage) : ld (stage),a
            cp 1 : call z,opening
.sl:        call stagecard
            call playstage
            ld a,(stagedone) : cp 2 : jr z,.over
            call results
            ld a,(stage) : cp 6 : jr z,.won
            inc a : ld (stage),a
            ld hl,maxstage : cp (hl) : jr c,.sl
            ld (hl),a : jr .sl
.won:       call ending
.over:      call hientry
            call store_save
            jp attract

; ---------------------------------------------------------------------
video_init: ld a,$CF : out (3),a : ld a,$BF : out (3),a : ld a,$07 : out (3),a      ; PIO B: bit 6 the speaker
            ld a,$CF : out (1),a : ld a,$FF : out (1),a : ld a,$07 : out (1),a      ; PIO A: the joystick
            xor a : out (P_SPK),a : out (P_ROM),a : out (P_COL),a
            ld a,1 : in a,($09)         ; the 40-column dot clock (A8 high)
            ld hl,crtc_40 : call set_crtc
            ld a,$8D : out (P_VID),a    ; the letters: the second half of bank 13
            ld hl,letters : ld de,$F800+64*16 : ld bc,$4000
            jp put_chars
set_crtc:   ld bc,$1000
.r:         ld a,c : out (P_CA),a : ld a,(hl) : out (P_CD),a : inc hl : inc c : djnz .r
            ret
; 40 x 27 cells of 8 x 8: 54 characters of 4 T a line, 39 rows and a line: 313 lines, 216 of them picture
crtc_40:    db $35,$28,$2C,$34,$26,$01,0,$20,$48,$07,$20,$07,$00,$00,$00,$00
crtc_80:    db $6B,$50,$59,$37,$1B,$05,$18,$1A,$48,$0A,$2A,$0A,$20,$00,$00,$00

; ---------------------------------------------------------------------
; CP/M
bdos:       ld a,CPM : out (P_MEM),a
            ei : call 5 : di
            push af : ld a,HOME : out (P_MEM),a : pop af : ret
; open_file: HL -> name (11 characters).  Z if it isn't there.
open_file:  push hl
            ld hl,fcb : ld de,fcb+1 : ld bc,35 : ld (hl),0 : ldir
            pop hl : ld de,fcb+1 : ld bc,11 : ldir
            ld de,fcb : ld c,15 : call bdos : inc a : ret
; read_recs: B records to HL -> Z if all were read
read_recs:  push bc : push hl
            ex de,hl : ld c,26 : call bdos
            ld de,fcb : ld c,20 : call bdos
            pop hl : pop bc : or a : ret nz
            ld de,128 : add hl,de : djnz read_recs
            xor a : ret

; load_all: the packed store, 8K at a time; the title picture as soon as it is here, a bar under it
load_all:   call page
            ld hl,ld_txt : call printlines : call display_on
            ld hl,f_dat : call open_file : jp z,io_error
            ld a,STORE0 : ld (ld_bank),a
            ld hl,0 : ld (ld_addr),hl
            ld b,STORERECS/64
.l:         push bc
            ld hl,SCRATCH : ld b,64 : call read_recs : jp nz,io_error
            ld hl,SCRATCH : ld de,(ld_addr) : ld bc,$2000 : ld a,(ld_bank) : call to_bank
            bit 7,d : jr z,.same
            ld hl,ld_n : inc (hl) : ld e,(hl) : ld d,0 : ld hl,store_ports : add hl,de : ld a,(hl) : ld (ld_bank),a
            ld de,0
.same:      ld (ld_addr),de
            ld hl,ld_k : inc (hl) : ld a,(hl)
            cp TITLE8 : jr nz,.bar
            ld a,PIC_TITLE : ld hl,ld_txt2 : call picpage
.bar:       call wait_vb
            ld a,LIME : ld (pen),a
            ld a,(ld_k) : dec a : ld l,a : ld h,0 : ld de,40-STORERECS/64 : srl e : add hl,de : ld e,l
            ld d,24 : ld hl,bar_txt : call printat
            pop bc : dec b : jp nz,.l
            ret
io_error:   call page : ld hl,io_txt : call printlines : call display_on
.w:         call idle_field : call read_keys : ld a,(k_new) : and KN_FIRE : jr z,.w

; quit_dos: the 80-column screen and CP/M back
quit_dos:   di
            ld sp,STACKTOP
            call display_off
            xor a : out (P_SPK),a
            in a,($09)                  ; the 80-column dot clock (A8 low)
            ld a,$80 : out (P_VID),a : ld a,$20 : ld hl,$F000 : call .fill
            ld a,$90 : out (P_VID),a : xor a : ld hl,$F000 : call .fill
            ld a,$80 : out (P_VID),a : ld a,$40 : out (P_COL),a : ld a,2 : ld hl,$F800 : call .fill
            ld hl,crtc_80 : call set_crtc
            xor a : out (P_ROM),a : out (P_COL),a : out (P_VID),a
            ld a,CPM : out (P_MEM),a
            ei : jp 0
.fill:      ld d,h : ld e,l : inc de : ld bc,2047 : ld (hl),a : ldir : ret

; ---- high scores, stages reached and settings: TIGER.HI, one record
SVLEN       equ 34
load_save:  ld hl,f_hi : call open_file : ret z
            ld hl,svbuf : ld b,1 : call read_recs : ret nz
            call sv_sum : ld hl,svbuf+33 : cp (hl) : ret nz
            ld a,(svbuf) : cp 'T' : ret nz
            ld hl,svbuf+4 : ld de,hitab : ld bc,25 : ldir
            ld a,(hl) : dec a : cp 6 : ret nc
            inc a : ld (maxstage),a : inc hl
            ld a,(hl) : cp 3 : ret nc
            ld (diff),a : inc hl
            ld a,(hl) : ld b,a : and 1 : ld (music_vol),a : ld a,b : rrca : and 1 : ld (sfx_vol),a
            ret
store_save: ld hl,sv_magic : ld de,svbuf : ld bc,4 : ldir
            ld hl,hitab : ld bc,25 : ldir
            ld a,(maxstage) : ld (de),a : inc de
            ld a,(diff) : ld (de),a : inc de
            ld a,(sfx_vol) : add a,a : ld hl,music_vol : add a,(hl) : ld (de),a
            call sv_sum : ld (svbuf+33),a
            ld hl,f_hi : call open_file : ret z             ; (the file is on the disk already: nothing to make)
            ld de,svbuf : ld c,26 : call bdos
            ld de,fcb : ld c,21 : call bdos
            ld de,fcb : ld c,16 : jp bdos
sv_sum:     ld hl,svbuf : ld b,33 : ld a,$5A
.l:         add a,(hl) : rlca : inc hl : djnz .l
            ret
sv_magic:   db "TGHI"
f_dat:      db "TIGER   DAT"
f_hi:       db "TIGER   HI "

            include "input.asm"
            include "text.asm"
            include "front.asm"
            include "stage.asm"
            include "logic.asm"
            include "audio.asm"
            include "synth.asm"
            include "sounds.asm"
letters:    incbin "../build/font.bin"

himg:
            include "engine.asm"

            org himg
vars_start:
hero:       ds 16
enemy:      ds 16
vars0:                              ; cleared at the start of every stage
epresent:   ds 1
stagedone:  ds 1
sfxreq:     ds 1
tick:       ds 1
threat:     ds 1
bowed:      ds 1
huddirty:   ds 1
hitstop:    ds 1
vicflag:    ds 1
duelhit:    ds 1
cmd:        ds 1
cmdh:       ds 1
ctrflag:    ds 1
deadcnt:    ds 1
retreat:    ds 1
riposte:    ds 1
reacted:    ds 1
aicount:    ds 1
fadecnt:    ds 1
bossend:    ds 1
rockst:     ds 1
rockx:      ds 1
rocky:      ds 1
rockt:      ds 1
hazard:     ds 1
curlvl:     ds 1
aiflags:    ds 1
entr:       ds 1
evadep:     ds 1
guardp:     ds 1
aibase:     ds 1
skos:       ds 1
sclean:     ds 1
sretry:     ds 1
democnt:    ds 2
manual:     ds 1
hfacing:    ds 1
herovis:    ds 1
hvx:        ds 1                    ; where they are drawn, in units of 4 pixels: Ren on the screen, his opponent in the stage
evx:        ds 1
spk_t:      ds 1
spk_x:      ds 1
spk_row:    ds 1
parts:      ds 24                   ; 8 x (x, y, time)
vars0_end:
autop:      ds 1                    ; (tests set it: the demo's player plays the game)
stage:      ds 1
diff:       ds 1
seed:       ds 2
score:      ds 2
retries:    ds 1
kos:        ds 1
cleanw:     ds 1
maxstage:   ds 1
startstage: ds 1
demo:       ds 1
tmpcnt:     ds 1
namepos:    ds 1
hitab:      ds 25                   ; 5 x (3 letters, score)
evptr:      ds 2
levels:     ds 2
ptype:      ds 1
stmus:      ds 2
foename:    ds 2
prevst:     ds 1
k_now:      ds 1
k_new:      ds 1
pen:        ds 1
dl_n:       ds 1                    ; what is drawn: new and last time's
dl_new:     ds 84
dl_on:      ds 1
dl_old:     ds 84
ld_bank:    ds 1
ld_addr:    ds 2
ld_n:       ds 1
ld_k:       ds 1
fcb:        ds 36
svbuf:      ds 128
music_vol:  ds 1
sfx_vol:    ds 1
sfx_pri:    ds 1
snd_on:     ds 1
m_chan1:    ds 16
m_chan2:    ds 16
m_chan3:    ds 16
m_chsfx:    ds 16
vars_end:
            assert vars_end < $7F00
