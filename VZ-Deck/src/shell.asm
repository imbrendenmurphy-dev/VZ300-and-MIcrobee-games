; VZ-DECK 2.0.  VIBED BY BPM 2026-27
; The browser only: every kind of music is played by a PLAYxxx.VZ plug-in.
; Screen: 48 lines of 128x64 graphics (the icon tabs) over 12 rows of text, or 16 rows of text.
;
; 8000-B07F this program     B080 directory records   C800 pointers to them   CA00 long names
; EA00 DECK.CFG              F200 working variables   F800 the DOS's sector buffer
; 7C00-7D5F is kept while a plug-in runs; 7FC0 (HO) is the hand-over block to and from plug-ins
VRAM    EQU 0x7000
TV      EQU 0x7200        ; text under the icon bar
ENT     EQU 0xB080
RECSZ   EQU 24
MAXENT  EQU 250
PTR     EQU 0xC800
LFN     EQU 0xCA00
CFG     EQU 0xEA00
CREC    EQU 0xEC00        ; recently played: 8 x 64
CFAV    EQU 0xEE00        ; favourites: 16 x 64
HO      EQU 0x7FC0
HOOK    EQU 0x787D        ; the ROM's interrupt routine calls this every field
LATCH   EQU 0x6800
CLS     EQU 0x01C9
PRINT   EQU 0x28A7
OUTCH   EQU 0x41FA
D_ROOT  EQU 0x4A8D
D_DIR1  EQU 0x4A7A
D_NEXT  EQU 0x48BF
D_NCLUS EQU 0x49F8
D_RDSEC EQU 0x575D
D_WRSEC EQU 0x568C
D_C2S   EQU 0x480D
D_READ  EQU 0x578E
D_BASIC EQU 0x4C4E
D_CLI   EQU 0x4AD2
D_LAUNCH EQU 0x5BBD

; ---- kept while a plug-in runs
path    EQU 0x7C00        ; 120, ends in 0
pathlen EQU 0x7C78
tab     EQU 0x7C79        ; 0 files, 1 favourites, 2 recent, 3 utilities, 4 setup
NTAB    EQU 5
curname EQU 0x7C7A        ; 11: where the cursor goes when a list is read
joyon   EQU 0x7C85
nplug   EQU 0x7C86
plugs   EQU 0x7C87        ; 12 x (type 3, cluster 4, size 2)
shcl    EQU 0x7CF3        ; SHELL.VZ: cluster 4, size 2
cfgcl   EQU 0x7CF9        ; DECK.CFG: cluster 4
set     EQU 0x7CFD        ; settings, as in DECK.CFG
s_th    EQU 0x7CFD        ; colours 0-3
s_ou    EQU 0x7CFE        ; sound output 0-3
s_so    EQU 0x7CFF        ; sort: 0 name, 1 newest, 2 biggest
s_la    EQU 0x7D00        ; 0 icons, 1 full list
s_bo    EQU 0x7D01        ; start-up screen
s_st    EQU 0x7D02        ; 1: start in the last folder
s_tr    EQU 0x7D03        ; split line trim, 4 = none
s_sp    EQU 0x7D04        ; 1: colour bands in the text
s_jo    EQU 0x7D05        ; the SD loader's own pad socket: 0 leave it, 1 on (JOY), 2 off (NOJOY)
s_jt    EQU 0x7D06        ; (not used)
s_rt    EQU 0x7D07        ; (not used)
flines  EQU 0x7D08        ; 2: lines in a TV field, as measured
newdos  EQU 0x7D0A        ; 1: VZDOS 2.40 or later, safe to save with
PEND    EQU 0x7D0B

; ---- working variables
V0      EQU 0xF200
count   EQU 0xF200
cur     EQU 0xF201
top     EQU 0xF202
lastkey EQU 0xF203
rpt     EQU 0xF204
lz      EQU 0xF205
wptr    EQU 0xF206
numv    EQU 0xF208        ; 4
gap     EQU 0xF20C
swapped EQU 0xF20D
nosort  EQU 0xF20E
fcnt    EQU 0xF20F        ; counts fields while the icon bar is up
idle    EQU 0xF210
infod   EQU 0xF211        ; 1: the info line needs drawing
lrows   EQU 0xF212
tbase   EQU 0xF213        ; 2
split   EQU 0xF215        ; 1: the interrupt draws the split
ln1     EQU 0xF216
lbase   EQU 0xF217
inv     EQU 0xF218
cfgok   EQU 0xF219        ; 1: DECK.CFG is there and can be saved to
setd    EQU 0xF21A        ; 1: settings not saved yet
lfnok   EQU 0xF21B
lfnsum  EQU 0xF21C
fdlen   EQU 0xF21D
fdbuf   EQU 0xF21E        ; 8
fdmax   EQU 0xF226
nment   EQU 0xF227
omode   EQU 0xF228
andv    EQU 0xF229
xorv    EQU 0xF22A
msgon   EQU 0xF22B
sidx    EQU 0xF22C
fancy   EQU 0xF22D        ; 1: the whole text window is coloured, line by line
altc    EQU 0xF22E
svsp    EQU 0xF268        ; 2
rowtab  EQU 0xF26A        ; 22
cname   EQU 0xF230        ; 11
lfnbuf  EQU 0xF240        ; 39
ebuf    EQU 0xF280        ; 64: a favourite or recent entry (name 11, attribute, path 52)
newpath EQU 0xF2C0        ; 64
jn      EQU 0xF300        ; 2: joystick test: held now, pad 1 and pad 2
jseen   EQU 0xF302        ; 2: pressed at some time
jheld   EQU 0xF304        ; 2: never let go
jopp    EQU 0xF306        ; 2: opposites together
jflk    EQU 0xF308        ; 2: fields in which the signal flickered
jtime   EQU 0xF30A
jpad    EQU 0xF30B
jkey    EQU 0xF30C
rtab    EQU 0xF310        ; 2: RAM test: this machine's memory areas
r_hi    EQU 0xF312        ; the area being tested: first page
r_pg    EQU 0xF313        ; pages
r_map   EQU 0xF314        ; port 0x37
r_lay   EQU 0xF315        ; strip of the map, 0 or 1; 2 = not on it
r_bits  EQU 0xF316        ; address lines to try
r_base  EQU 0xF317        ; and the page to try them from
r_idx   EQU 0xF318
r_acc   EQU 0xF319
r_cell  EQU 0xF31A
r_cbad  EQU 0xF31B
r_rbad  EQU 0xF31C
r_pbad  EQU 0xF31D
r_len   EQU 0xF31E
r_pass  EQU 0xF31F
r_flt   EQU 0xF320
r_col   EQU 0xF321
r_bit   EQU 0xF322        ; 2
r_view  EQU 0xF324        ; 1: the 128K view is on the screen
SEND    EQU 0xF330
SHAD    EQU 0xF400        ; 896: the view that is not on the screen, drawn all the same

start:  DI
        LD SP,0xFFFF
        IM 1
        LD HL,V0
        LD DE,V0+1
        LD BC,SEND-V0-1
        LD (HL),0
        LDIR
        XOR A
        LD (LATCH),A
        LD (0x783B),A
        LD HL,isr
        LD (HOOK+1),HL
        LD A,0xC3
        LD (HOOK),A
        LD HL,(HO)
        LD DE,0-0x4456
        ADD HL,DE
        LD A,H
        OR L
        JP Z,warm
        ; ---- power-on
        LD HL,path
        LD DE,path+1
        LD BC,PEND-path-1
        LD (HL),0
        LDIR
        LD HL,defset
        LD DE,set
        LD BC,11
        LDIR
        CALL CLS
        DI
        CALL measure
        LD HL,(0x5698)    ; VZDOS 2.32's sector writer puts the top byte of the sector to 0:
        LD DE,0x003E      ; not safe past 8 GB, so nothing is saved with it
        OR A
        SBC HL,DE
        JR Z,st_od
        LD A,1
        LD (newdos),A
st_od:  CALL joyfind
        CALL goroot
        LD A,1
        LD (nosort),A
        CALL readdir
        CALL plscan
        CALL cfgload
        LD HL,CFG+8
        LD DE,set
        LD BC,11
        LD A,(cfgok)
        OR A
        JR Z,st_ns
        LDIR
st_ns:  CALL setchk
        CALL jset
        CALL joyfind
        LD A,(s_th)
        LD (HO+31),A
        XOR A
        LD (HO+30),A
        CALL applyset
        LD A,(s_bo)
        OR A
        CALL NZ,bootscr
        CALL goroot
        LD A,(s_st)
        OR A
        JP Z,enter0
        LD A,(CREC)
        OR A
        JP Z,enter0
        LD HL,CREC
        LD DE,curname
        LD BC,11
        LDIR
        LD HL,CREC+12
        CALL gopath
        JP Z,enter0
        CALL goroot
        JP enter0
warm:   LD (HO),HL        ; back from a plug-in: same folder, same tab
        LD A,(HO+31)
        AND 3
        LD HL,s_th
        CP (HL)
        JR Z,wa_1
        LD (HL),A
        LD A,1
        LD (setd),A
wa_1:   CALL cfgload
        CALL applyset
enter0: CALL scan
        LD (lastkey),A

; ---- draw everything for the current tab
fresh:  LD SP,0xFFFF
        CALL scrinit
newlist: LD SP,0xFFFF
        CALL readlist
        CALL placecur
redraw: CALL drawpath
        CALL drawlist
        CALL dirty
keys:   LD SP,0xFFFF
        CALL getkey
        OR A
        JR Z,k_idle
ks_0:   LD HL,keytab
        LD B,A
ks_l:   LD A,(HL)
        OR A
        JR Z,keys
        INC HL
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        CP B
        JR NZ,ks_l
        EX DE,HL
        JP (HL)
k_idle: LD A,(infod)
        OR A
        JR Z,ki_1
        XOR A
        LD (infod),A
        CALL drawinfo
        JR keys
ki_1:   CALL flushset
        JR keys
keytab: DB 1
        DW k_up
        DB "."
        DW k_up
        DB 2
        DW k_down
        DB " "
        DW k_down
        DB 3
        DW k_left
        DB "M"
        DW k_left
        DB 4
        DW k_right
        DB ","
        DW k_right
        DB 5
        DW k_open
        DB 13
        DW k_open
        DB "A"
        DW k_pgup
        DB "Z"
        DW k_pgdn
        DB "U"
        DW k_parent
        DB "F"
        DW k_find
        DB "V"
        DW k_fave
        DB "S"
        DW k_sort
        DB "L"
        DW k_layout
        DB "T"
        DW k_theme
        DB "O"
        DW k_out
        DB "B"
        DW k_basic
        DB "C"
        DW k_cli
        DB "J"
        DW jtest
        DB "R"
        DW ramtest
        DB "E"
        DW k_vzed
        DB "P"
        DW k_music
        DB "H"
        DW k_help
        DB 0

; ---------------------------------------------------------------- moving about
k_up:   LD A,(cur)
        LD B,A
        PUSH BC
        CALL goup
        JR k_mv
k_down: LD A,(cur)
        LD B,A
        PUSH BC
        CALL godown
k_mv:   POP BC            ; B = the row it was on, CY = the list scrolled
        PUSH AF
        LD A,(cur)
        CP B
        JR NZ,km_1
        POP AF
        JP keys
km_1:   CALL dirty
        POP AF
        JR C,km_all
        LD A,B
        CALL draw1
        LD A,(cur)
        CALL draw1
        CALL drawcnt
        JP keys
km_all: CALL drawlist
        CALL drawcnt
        JP keys
k_pgup: LD A,(lrows)
        LD B,A
kpu:    CALL goup
        DJNZ kpu
        JR km_pg
k_pgdn: LD A,(lrows)
        LD B,A
kpd:    CALL godown
        DJNZ kpd
km_pg:  CALL dirty
        JR km_all
goup:   LD A,(cur)        ; CY = scrolled
        OR A
        RET Z
        DEC A
        LD (cur),A
        LD HL,top
        CP (HL)
        JR C,gu_1
        OR A
        RET
gu_1:   LD (HL),A
        SCF
        RET
godown: LD A,(count)
        LD C,A
        LD A,(cur)
        INC A
        CP C
        CCF
        JR NC,gd_1
        OR A
        RET
gd_1:   LD (cur),A
        LD HL,top
        SUB (HL)
        LD HL,lrows
        CP (HL)
        CCF
        RET NC
        LD HL,top
        INC (HL)
        SCF
        RET

k_left: LD A,(tab)
        DEC A
        JP P,k_tab
        LD A,NTAB-1
        JR k_tab
k_right: LD A,(tab)
        INC A
        CP NTAB
        JR C,k_tab
        XOR A
k_tab:  PUSH AF
        CALL keepcur
        POP AF
        LD (tab),A
        CALL drawtabs
        JP newlist
keepcur: LD A,(tab)       ; remember the file under the cursor, for coming back to FILES
        OR A
        RET NZ
        LD A,(count)
        OR A
        RET Z
        LD A,(cur)
        CALL recptr
        INC HL
        LD DE,curname
        LD BC,11
        LDIR
        RET

k_sort: LD HL,s_so
        LD A,(HL)
        INC A
        CP 3
        JR C,kso_1
        XOR A
kso_1:  LD (HL),A
        CALL keepcur
        CALL touch
        LD A,(tab)
        OR A
        CALL Z,sort
        CALL placecur
        CALL drawlist
        CALL drawcnt
        LD HL,t_sort
        CALL message
        LD A,(s_so)
        LD HL,v_sort
        CALL putval
        JP keys
k_layout: LD HL,s_la
        LD A,(HL)
        XOR 1
        LD (HL),A
        CALL touch
        CALL keepcur
        CALL applyset
        JP fresh
k_theme: LD HL,s_th
        LD A,(HL)
        INC A
        AND 3
        LD (HL),A
        CALL touch
        CALL applyset
rescr:  CALL scrinit      ; same list, new look
        JP redraw
k_out:  LD HL,s_ou
        LD A,(HL)
        INC A
        AND 3
        LD (HL),A
        CALL touch
        LD HL,t_out
        CALL message
        LD A,(s_ou)
        LD HL,v_out
        CALL putval
        CALL tone
        JP keys
touch:  LD A,1            ; a setting changed: saved once the keys have been quiet a while
        LD (setd),A
        RET
dirty:  XOR A
        LD (idle),A
        INC A
        LD (infod),A
        RET

; ---------------------------------------------------------------- leaving
keyup:  LD B,75           ; let go first, or BASIC gets a B (1.5 s at most)
ku_1:   PUSH BC
        CALL vsync
        CALL sc_kb
        POP BC
        OR A
        JR Z,ku_2
        DJNZ ku_1
ku_2:   JP vsync
leave:  CALL flushset     ; give the machine back as the ROM expects it
        CALL spoff
        LD A,0xC9
        LD (HOOK),A
        JP tplain
k_basic: LD SP,0xFFFF
        CALL keyup
        CALL leave
        LD HL,0x7AE9      ; an empty BASIC program: the DOS left the program start (78A4)
        LD (0x78A4),HL    ; pointing at VZ-DECK, so the first line typed overwrote it
        XOR A
        LD (HL),A
        INC HL
        LD (HL),A
        INC HL
        LD (0x78F9),HL
        LD (0x78FB),HL
        LD (0x78FD),HL
        JP D_BASIC
k_cli:  LD SP,0xFFFF
        CALL keyup
        CALL leave
        JP D_CLI

; ---------------------------------------------------------------- opening things
k_open: LD A,(count)
        OR A
        JP Z,keys
        LD A,(tab)
        CP 4
        JP Z,setup
        CP 3
        JP Z,util
        OR A
        JR NZ,op_ent
        LD A,(cur)
        CALL recptr
        LD A,(HL)
        OR A
        JP Z,parent
        DEC A
        JR Z,op_dir
        PUSH HL
        CALL keepcur
        POP HL
        PUSH HL
        CALL mkentry      ; NZ: the path is too long to remember
        POP HL
        JR NZ,op_play
        PUSH HL
        CALL addrec
        POP HL
op_play: CALL isvz
        JP Z,run
        CALL plugfind
        JP Z,plugrun
        LD HL,t_noplay
        CALL message
        JP keys
op_dir: CALL enterdir
        JP NZ,op_deep
        XOR A
        LD (curname),A
        JP newlist
op_deep: LD HL,t_deep
        CALL message
        JP keys
op_ent: LD A,(cur)        ; a favourite or recent: find it again by name
        CALL getent
        LD HL,t_look
        CALL message
        LD HL,ebuf+12
        CALL gopath
        JR NZ,op_gone
        LD A,1
        LD (nosort),A
        CALL readdir
        LD HL,ebuf
        CALL findname
        JR NZ,op_gone
        LD A,(ebuf+11)
        AND 0x10
        JR NZ,op_edir
        PUSH HL
        LD HL,ebuf
        LD DE,curname
        LD BC,11
        LDIR
        CALL addrec
        POP HL
        JP op_play
op_edir: CALL enterdir
op_ed2:        XOR A
        LD (curname),A
        LD (tab),A
        CALL drawtabs
        JP newlist
op_gone: LD HL,t_gone
op_lost: PUSH HL
        CALL readlist
        CALL placecur
        CALL drawpath
        CALL drawlist
        POP HL
        CALL message
        JP keys
getent: CALL recptr       ; A = row -> ebuf = its entry
        LD DE,RECSZ-1
        ADD HL,DE
        LD A,(HL)
        CALL entptr
        LD DE,ebuf
        LD BC,64
        LDIR
        RET
entptr: LD L,A            ; A = slot -> HL = entry in the list this tab shows
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,CFAV
        LD A,(tab)
        CP 2
        JR NZ,en_1
        LD DE,CREC
en_1:   ADD HL,DE
        RET

run:    PUSH HL           ; HL = record: the DOS's own stub loads and starts it
        CALL leave
        LD HL,t_load
        CALL PRINT
        POP HL
        INC HL
        PUSH HL
        LD B,8
ld_n:   LD A,(HL)
        CP ' '
        JR Z,ld_x
        CALL OUTCH
        INC HL
        DJNZ ld_n
ld_x:   LD A,13
        CALL OUTCH
        DI
        POP HL
        LD DE,0xFB28
        LD BC,11
        LDIR
        JP D_LAUNCH

k_parent: LD A,(tab)
        OR A
        JP NZ,keys
        LD A,(pathlen)
        CP 2
        JP C,keys
        XOR A
        CALL recptr
        LD A,(HL)
        OR A
        JP NZ,keys
parent: PUSH HL           ; HL = the ".." record
        LD HL,curname     ; the cursor goes to the folder we came out of
        LD B,11
pa_b:   LD (HL),' '
        INC HL
        DJNZ pa_b
        LD A,(pathlen)
        CP 2
        JR C,pa_r
        DEC A
        LD E,A
        LD D,0
        LD HL,path
        ADD HL,DE         ; the last '/'
pa_1:   DEC HL
        DEC A
        JR Z,pa_2
        LD B,A
        LD A,(HL)
        CP '/'
        LD A,B
        JR NZ,pa_1
pa_2:   INC A
        LD (pathlen),A
        INC HL
        LD DE,curname
        PUSH HL
pa_3:   LD A,(HL)
        CP '/'
        JR Z,pa_4
        LD (DE),A
        INC HL
        INC DE
        JR pa_3
pa_4:   POP HL
        LD (HL),0
pa_r:   POP HL
        CALL setclu
        JP newlist

enterdir: LD A,(pathlen)  ; HL = a folder's record: go in. NZ = too deep
        CP 108
        JR C,ed_1
        OR A
        RET
ed_1:   PUSH HL
        INC HL
        LD E,A
        LD D,0
        PUSH HL
        LD HL,path
        ADD HL,DE
        EX DE,HL
        POP HL
        LD B,8
ed_2:   LD A,(HL)
        CP ' '
        JR Z,ed_3
        LD (DE),A
        INC DE
        INC HL
        DJNZ ed_2
ed_3:   LD A,'/'
        LD (DE),A
        INC DE
        XOR A
        LD (DE),A
        LD HL,path
        EX DE,HL
        OR A
        SBC HL,DE
        LD A,L
        LD (pathlen),A
        POP HL
        CALL setclu
        XOR A
        RET
setclu: LD DE,13          ; HL = record: its cluster is the folder we are in
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD (0xFB45),DE
        LD A,D
        OR E
        LD E,(HL)
        INC HL
        LD D,(HL)
        LD (0xFB47),DE
        OR D
        OR E
        RET NZ
        JP D_ROOT
goroot: LD HL,path
        LD (HL),'/'
        INC HL
        LD (HL),0
        LD A,1
        LD (pathlen),A
        JP D_ROOT

gopath: LD DE,newpath     ; HL = "/A/B/",0: go there. NZ = some of it is missing
        LD BC,52
        LDIR
        XOR A
        LD (DE),A
        CALL goroot
        LD HL,newpath
gp_l:   INC HL
        LD A,(HL)
        OR A
        RET Z
        LD DE,cname
        LD B,8
gp_c:   LD A,(HL)
        OR A
        JR Z,gp_p
        CP '/'
        JR Z,gp_p
        LD (DE),A
        INC HL
        INC DE
        DJNZ gp_c
        JR gp_f
gp_p:   LD A,' '
gp_p1:  LD (DE),A
        INC DE
        DJNZ gp_p1
gp_f:   PUSH HL
        LD A,1
        LD (nosort),A
        CALL readdir
        CALL finddir
        JR NZ,gp_no
        CALL enterdir
gp_no:  POP HL
        RET NZ
        JR gp_l
finddir: LD A,(count)     ; the folder called cname -> Z, HL = record
        OR A
        JR Z,ff_no
        LD B,A
        LD C,0
ff_l:   LD A,C
        CALL recptr
        LD A,(HL)
        DEC A
        JR NZ,ff_n
        PUSH HL
        PUSH BC
        INC HL
        LD DE,cname
        LD B,8
        CALL cmpn
        POP BC
        POP HL
        RET Z
ff_n:   INC C
        DJNZ ff_l
ff_no:  OR 1
        RET
findname: LD (wptr),HL    ; HL = an 11-letter name -> Z, HL = record, C = row
        LD A,(count)
        OR A
        JR Z,ff_no
        LD B,A
        LD C,0
fn_l:   LD A,C
        CALL recptr
        PUSH HL
        PUSH BC
        INC HL
        LD DE,(wptr)
        LD B,11
        CALL cmpn
        POP BC
        POP HL
        RET Z
        INC C
        DJNZ fn_l
        JR ff_no
cmpn:   LD A,(DE)         ; Z if B bytes at HL match DE
        CP (HL)
        RET NZ
        INC HL
        INC DE
        DJNZ cmpn
        RET
placecur: XOR A           ; cursor on curname if it is in the list, else at the top
        LD (top),A
        LD (cur),A
        LD A,(tab)
        OR A
        RET NZ
        LD HL,curname
        LD A,(HL)
        OR A
        RET Z
        CALL findname
        RET NZ
        LD A,C
setcur: LD (cur),A        ; A = row: put the cursor there, about the middle of the screen
        LD C,A
        LD A,(lrows)
        LD B,A
        SRL A
        LD D,A
        LD A,C
        SUB D
        JR NC,sc_1
        XOR A
sc_1:   LD E,A            ; not past the last screenful
        LD A,(count)
        SUB B
        JR NC,sc_2
        XOR A
sc_2:   CP E
        JR NC,sc_3
        LD E,A
sc_3:   LD A,E
        LD (top),A
        RET

; ---------------------------------------------------------------- plug-in players
; The support files live in the folder SYS: PLAYxxx.VZ plays files of type xxx, and DECK.CFG. The root folder is
; looked at first, for SHELL.VZ and for cards laid out the old way; what is in SYS counts for more.
plscan: XOR A             ; the root folder has just been read
        LD (nplug),A
        CALL pladd
        LD HL,t_sys
        LD DE,cname
        LD BC,8
        LDIR
        CALL finddir
        RET NZ
        CALL enterdir
        CALL readdir      ; and on into pladd
pladd:  LD A,(count)
        OR A
        RET Z
        LD B,A
        LD C,0
ps_l:   PUSH BC
        LD A,C
        CALL recptr
        LD A,(HL)
        CP 2
        JR NZ,ps_n
        PUSH HL
        INC HL
        LD DE,t_shnm
        LD B,11
        CALL cmpn
        POP HL
        JR NZ,ps_c
        LD A,(pathlen)    ; the one the DOS starts is in the root
        DEC A
        JR NZ,ps_n
        LD BC,13
        ADD HL,BC
        LD DE,shcl
        LD BC,6
        LDIR
        JR ps_n
ps_c:   PUSH HL
        INC HL
        LD DE,t_cfnm
        LD B,11
        CALL cmpn
        POP HL
        JR NZ,ps_p
        LD BC,18          ; size: 2048 exactly, or it is not ours to write to
        ADD HL,BC
        LD A,(HL)
        CP 8
        JR NZ,ps_n
        LD BC,0-5
        ADD HL,BC
        LD DE,cfgcl
        LD BC,4
        LDIR
        JR ps_n
ps_p:   CALL isvz
        JR NZ,ps_n
        PUSH HL
        INC HL
        LD DE,t_play
        LD B,4
        CALL cmpn
        POP HL
        JR NZ,ps_n
        PUSH HL
        LD BC,5
        ADD HL,BC
        CALL pf_type      ; that type again: this one takes its place
        JR Z,ps_r
        LD A,(nplug)      ; DE = the first free place
        CP 12
        JR NC,ps_f
        INC A
        LD (nplug),A
ps_r:   LD BC,3
        LDIR
        POP HL
        LD BC,13
        ADD HL,BC
        LD BC,6
        LDIR
        PUSH HL
ps_f:   POP HL
ps_n:   POP BC
        INC C
        DEC B
        JP NZ,ps_l
        RET
plugfind: PUSH HL         ; HL = record -> Z, DE = plug entry, if a plug-in plays it
        PUSH BC
        LD BC,9
        ADD HL,BC
        CALL pf_type
        POP BC
        POP HL
        RET
pf_type: LD DE,plugs      ; HL = a type -> Z, DE = its entry; NZ, DE = past the last one
        LD A,(nplug)
        OR A
        JR Z,pf_no
        LD B,A
pf_l:   PUSH BC
        PUSH HL
        PUSH DE
        LD B,3
        CALL cmpn
        POP DE
        POP HL
        POP BC
        JR Z,pf_y
        LD A,E
        ADD A,9
        LD E,A
        JR NC,pf_m
        INC D
pf_m:   DJNZ pf_l
pf_no:  OR 1
pf_y:   RET
plugrun: PUSH DE          ; HL = record, DE = plug entry
        PUSH HL
        CALL flushset
        CALL spoff
        POP HL
        LD A,(joyon)
        LD (HO+2),A
        LD A,(s_ou)
        LD (HO+29),A
        LD A,(s_th)
        LD (HO+31),A
        PUSH HL
        LD BC,13
        ADD HL,BC
        LD DE,HO+3
        LD BC,8
        LDIR
        POP HL
        INC HL
        LD BC,11
        LDIR
        LD HL,shcl
        LD BC,6
        LDIR
        LD HL,0
        LD (HO),HL
        CALL tcls
        LD HL,t_load
        CALL PRINT
        DI
        LD A,0xC9
        LD (HOOK),A
        POP HL
        INC HL
        INC HL
        INC HL
        PUSH HL
        INC HL
        INC HL
        INC HL
        INC HL
        LD E,(HL)
        INC HL
        LD D,(HL)
        LD HL,511
        ADD HL,DE
        LD A,H
        SRL A
        LD B,A
        POP HL
        LD DE,0x9FE8      ; over the top of this program, but not over this part
        CALL rdsecs
        JP 0xA000
rdsecs: PUSH BC           ; HL -> cluster, DE = where to, B = sectors
        LD (0xFB80),DE
        LD DE,0xFA12
        LD BC,4
        LDIR
        CALL D_C2S
        CALL D_READ
        POP BC
rs_l:   DEC B
        JR Z,rs_x
        PUSH BC
        LD HL,(0xFB80)
        LD DE,512
        ADD HL,DE
        LD (0xFB80),HL
        CALL D_NEXT
        POP BC
        JR rs_l
rs_x:   LD HL,0xF800
        LD (0xFB80),HL
forget: LD HL,0xFFFF      ; the DOS must not think its buffer still holds the last sector
        LD (0xFB06),HL
        LD (0xFB08),HL
        RET

; ---------------------------------------------------------------- the icon bar
; The ROM calls this at every field sync. The 6847 steps to its next row at about T 15-30 of a
; line, so the change to text lands at T 35 of the line (README of VZonPC; Argosy's split).
isr:    LD A,(split)      ; 94 T have gone by
        OR A
        JP Z,is_off
        LD A,(fancy)
        OR A
        JR NZ,fz
        LD A,(ln1)        ; ---- busy: the icons and the path line only
        LD B,A
is_1:   LD C,13           ; 228 T a turn
is_2:   DEC C
        JR NZ,is_2
        RET NZ
        DJNZ is_1
gmode:  LD A,0x18
        LD (LATCH),A
        LD B,53
is_3:   LD C,13
is_4:   DEC C
        JR NZ,is_4
        RET NZ
        DJNZ is_3
        LD B,3
is_5:   DJNZ is_5
        JP is_6
is_6:   NOP
        NOP
        LD A,(lbase)
        LD (LATCH),A
        LD B,12
is_7:   LD C,13
is_8:   DEC C
        JR NZ,is_8
        RET NZ
        DJNZ is_7
        LD A,(altc)
        LD (LATCH),A
        LD B,12
is_9:   LD C,13
is_a:   DEC C
        JR NZ,is_a
        RET NZ
        DJNZ is_9
        LD A,(lbase)
        LD (LATCH),A
        JP is_x
; ---- waiting for a key: every line of text gets its own colours, as VZ-ED's styles do.
; HALT met the field sync to 0-3 T; one look at the sync's end (line 56) trims that to 0-1.
fz:     LD B,55
fz_1:   LD C,13
fz_2:   DEC C
        JR NZ,fz_2
        RET NZ
        DJNZ fz_1
        LD A,4
fz_3:   DEC A
        JR NZ,fz_3
        NOP
        NOP
        LD A,(LATCH)
        RLA
        JR C,fz_4
        LD A,0
fz_4:   LD A,(ln1)
        SUB 56
        LD B,A
fz_5:   LD C,13
fz_6:   DEC C
        JR NZ,fz_6
        RET NZ
        DJNZ fz_5
        LD A,0x18
        LD (LATCH),A
        LD (svsp),SP
        LD SP,rowtab
        LD HL,LATCH
        POP DE            ; D = most of the row, E = columns 10-13
        LD B,53
fz_7:   LD C,13
fz_8:   DEC C
        JR NZ,fz_8
        RET NZ
        DJNZ fz_7
        LD B,9
fz_9:   DJNZ fz_9
        RET NZ
        INC BC
        LD BC,0x0B0C      ; 11 rows of 12 lines
fl_1:   LD (HL),D         ; 7     T 37: the border
        LD A,I            ; 54
        LD A,I
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        LD (HL),E         ; 7     T 98: column 10
        LD A,I            ; 9
        LD (HL),D         ; 7     T 114: column 14
        LD A,5            ; 87
fl_2:   DEC A
        JR NZ,fl_2
        RET NZ
        DEC C             ; 57, both ways
        JR Z,fl_3
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        NOP
        JP fl_1
fl_3:   POP DE
        LD C,12
        DEC B
        JP Z,fl_4
        JP fl_1
fl_4:   LD A,(lbase)
        LD (LATCH),A
        LD SP,(svsp)
is_x:   LD HL,fcnt
        INC (HL)
        POP HL
        POP HL
        POP DE
        POP BC
        POP AF
        EI
        RETI
is_off: POP HL            ; no split: interrupts stay off
        POP HL
        POP DE
        POP BC
        POP AF
        RETI
spoff:  DI                ; plain text screen
        XOR A
        LD (split),A
        LD A,(lbase)
        LD (LATCH),A
        RET
vsync:  LD A,(split)
        OR A
        JR Z,vs_1
        EI
        HALT
        RET
waitk:  LD A,(split)      ; a field with the colours on: nothing to do but look at the keys
        OR A
        JR Z,vsync
        LD A,(lastkey)
        OR A
        JR Z,wk_1
        LD A,(rpt)        ; not while a key repeats: they would flicker
        CP 4
        JR C,vsync
wk_1:   LD A,1
        LD (fancy),A
        EI
        HALT
        XOR A
        LD (fancy),A
        RET
vs_1:   LD A,(LATCH)
        RLCA
        JR NC,vs_1
vs_2:   LD A,(LATCH)
        RLCA
        JR C,vs_2
        RET

; the picture ends where field sync starts, so the next one starts (lines - 192) later:
; 118 on a 310-line machine, 120 on a 312-line one
measure: LD HL,LATCH
        LD DE,0
me_1:   BIT 7,(HL)
        JR Z,me_1
me_2:   BIT 7,(HL)
        JR NZ,me_2
me_3:   INC DE            ; 30 T a turn, both halves
        BIT 7,(HL)
        JR Z,me_3
me_4:   INC DE
        BIT 7,(HL)
        JR NZ,me_4
        LD H,D
        LD L,E
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE         ; x 5 / 38 = lines
        LD DE,19
        ADD HL,DE
        LD DE,38
        LD BC,0xFFFF
me_5:   INC BC
        OR A
        SBC HL,DE
        JR NC,me_5
        LD (flines),BC
        RET

; ---- settings -> how things look and sound
applyset: LD A,(s_th)     ; bit 0 light (inverse), bit 1 red (latch bit 4)
        LD B,A
        RRCA
        SBC A,A
        AND 0x40
        LD (inv),A
        LD (pc_inv+1),A
        LD A,B
        AND 2
        ADD A,A
        ADD A,A
        ADD A,A
        LD (lbase),A
        LD (0x783B),A
        LD B,A
        LD A,(s_sp)
        OR A
        JR Z,as_0
        LD A,0x10
as_0:   XOR B
        LD (altc),A
        LD A,(s_tr)
        LD B,A
        LD A,(flines)     ; gfx on 6 lines above the picture
        ADD A,58          ; = lines - 192 - 6, in a byte
        ADD A,B
        SUB 4
        LD (ln1),A
        CALL canspl       ; where the text goes
        LD HL,VRAM
        LD C,12
        JR NZ,as_1
        LD HL,TV
        LD C,8
as_1:   LD (tbase),HL
        LD A,C
        LD (lrows),A
        RET
canspl: LD A,(s_la)       ; Z: the icon bar can be shown
        OR A
        RET NZ
        LD HL,(flines)    ; 250-329 lines, or the field was never seen properly
        LD DE,0-250
        ADD HL,DE
        LD A,H
        OR A
        LD HL,VRAM
        RET NZ
        LD A,(flines)
        SUB 250
        CP 80
        JR NC,cs_no
        XOR A
        RET
cs_no:  OR 1
        RET
setchk: LD HL,set         ; settings from the card: nothing out of range
        LD DE,setmax
        LD B,11
sk_l:   LD A,(DE)
        CP (HL)
        JR NC,sk_1
        LD (HL),0
sk_1:   INC HL
        INC DE
        DJNZ sk_l
        RET
defset: DB 1,0,0,0,1,1,4,1,0,0,0
setmax: DB 3,3,2,1,1,1,8,1,2,0,0

scrinit: CALL spoff
        CALL tcls
        CALL canspl
        JR NZ,si_1
        LD A,1
        LD (split),A
        CALL vsync
si_1:   CALL drawtabs
        LD A,(lrows)
        ADD A,3
        CALL rowadr
        LD HL,t_help
        LD C,0x40
        JP puts
drawtabs: CALL canspl
        JR NZ,dt_lab
        LD HL,barpic
        LD DE,VRAM
        LD BC,512
        LDIR
        LD A,(tab)        ; a frame round the chosen one
        CALL tabpos
        LD L,E
        LD H,VRAM/256
        PUSH HL
        PUSH BC
        LD A,E
        ADD A,0xE0
        LD E,A
        LD D,0x71
dt_1:   LD A,0xFF
        LD (HL),A
        LD (DE),A
        INC HL
        INC DE
        DJNZ dt_1
        POP BC
        POP HL
        DEC B
        LD C,B
        LD B,14
dt_2:   LD DE,32
        ADD HL,DE
        LD A,(HL)
        OR 0xF0
        LD (HL),A
        PUSH HL
        LD E,C
        ADD HL,DE
        LD A,(HL)
        OR 0x0F
        LD (HL),A
        POP HL
        DJNZ dt_2
dt_lab: XOR A
        CALL rowadr
        LD HL,t_tabs
        LD B,0
dt_3:   LD A,(tab)
        CP B
        LD C,0
        JR Z,dt_4
        LD C,0x40
dt_4:   PUSH BC
        PUSH DE
        LD A,B
        CALL tabpos
        POP DE
        CALL putn
        POP BC
        INC B
        LD A,B
        CP NTAB
        JR NZ,dt_3
        RET
tabpos: PUSH HL           ; A = tab -> E = its first column, B = columns
        LD HL,tabx
        LD E,A
        LD D,0
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD A,(HL)
        SUB E
        LD B,A
        POP HL
        RET
tabx:   DB 0,6,12,20,26,32
t_tabs: DB " FILES FAVES RECENT  UTILS SETUP"

; ---------------------------------------------------------------- keyboard and joystick 1
joyfind: LD B,32          ; really there? ports with nothing behind them read as anything
jf_l:   IN A,(0x2C)
        AND 0x0F
        CP 0x0F
        JR NZ,jf_no
        IN A,(0x2E)
        BIT 4,A
        JR Z,jf_no
        DJNZ jf_l
        LD A,1
        JR jf_x
jf_no:  XOR A
jf_x:   LD (joyon),A
        RET
scan:   LD A,(joyon)      ; A = the key held (ASCII, or 1-5 for the joystick), 0 none
        OR A
        JR Z,sc_kb
        IN A,(0x2C)
        CPL
        LD B,A
        LD A,1
        BIT 0,B
        RET NZ
        INC A
        BIT 1,B
        RET NZ
        INC A
        BIT 2,B
        RET NZ
        INC A
        BIT 3,B
        RET NZ
        IN A,(0x2E)
        BIT 4,A
        LD A,5
        RET Z
sc_kb:  LD A,(LATCH)      ; all rows at once
        OR 0xC0
        INC A
        RET Z
        LD HL,0x68FE
        LD DE,keymap
        LD C,8
sk_r:   LD A,(HL)
        CPL
        LD B,6
sk_b:   RRCA
        JR NC,sk_n
        PUSH AF
        LD A,(DE)
        OR A
        JR NZ,sk_y
        POP AF
sk_n:   INC DE
        DJNZ sk_b
        RLC L
        DEC C
        JR NZ,sk_r
        XOR A
        RET
sk_y:   POP BC
        RET
keymap: DB "TW",0,"EQR"
        DB "GS",0,"DAF"
        DB "BX",0,"CZV"
        DB "52",0,"314"
        DB "N.",0,", M"
        DB "69-807"
        DB "YO",13,"IPU"
        DB "HL:K;J"

getkey: CALL bands
gk_l:   CALL waitk        ; A = a new or repeating key; 0 = nothing for a while and work to do
        CALL scan
        LD HL,lastkey
        OR A
        JR NZ,gk_some
        LD (HL),A
        LD HL,idle
        INC (HL)
        LD A,(HL)
        CP 4
        JR Z,gk_i
        CP 60
        JR C,gk_l
        LD (HL),5
        LD A,(setd)
        OR A
        JR Z,gk_l
        XOR A
        RET
gk_i:   LD A,(infod)
        OR A
        JR Z,gk_l
        XOR A
        RET
gk_some: LD B,A
        XOR A
        LD (idle),A
        LD A,B
        CP (HL)
        JR Z,gk_same
        LD (HL),A
        LD A,16
        LD (rpt),A
        LD A,B
        RET
gk_same: CP 3             ; only up, down and the page keys repeat
        JR C,gk_r
        CP '.'
        JR Z,gk_r
        CP ' '
        JR Z,gk_r
        CP 'A'
        JR Z,gk_r
        CP 'Z'
        JR NZ,gk_l
gk_r:   LD HL,rpt
        DEC (HL)
        JR NZ,gk_l
        LD (HL),3
        LD A,B
        RET

        ; everything a plug-in's loading needs is below here
LOWEND:

bands:  LD A,(tbase+1)    ; the colours of the 11 rows the beam code does
        CP TV/256
        RET NZ
        LD A,(lbase)
        LD C,A
        LD A,(altc)
        LD B,A            ; B = the other colour set, C = the usual one
        LD HL,rowtab
        LD (HL),C         ; the tabs
        INC HL
        LD (HL),C
        INC HL
        LD (HL),B         ; the path
        INC HL
        LD (HL),B
        INC HL
        LD A,(top)
        LD E,A
        LD D,8
bd_1:   LD A,(count)      ; E = item, D = rows to go
        DEC A
        CP E
        JR C,bd_no
        LD A,(count)
        OR A
        JR Z,bd_no
        LD A,(cur)
        CP E
        JR Z,bd_sel
        LD A,(tab)
        CP 3
        JR NC,bd_no
        LD (HL),B         ; a file: its type
        INC HL
        LD (HL),C
        JR bd_2
bd_sel: LD (HL),B
        INC HL
        LD (HL),B
        JR bd_2
bd_no:  LD (HL),C
        INC HL
        LD (HL),C
bd_2:   INC HL
        INC E
        DEC D
        JR NZ,bd_1
        LD (HL),B         ; the info line
        INC HL
        LD (HL),B
        RET

; ---------------------------------------------------------------- lists
readlist: LD A,(tab)
        OR A
        JR Z,rl_dir
        CP 3
        JR NC,rl_set
        XOR A             ; favourites and recents: records made from DECK.CFG
        LD (count),A
        LD HL,ENT
        LD (wptr),HL
        LD B,16
        LD A,(tab)
        CP 2
        JR NZ,rl_1
        LD B,8
rl_1:   LD C,0
rl_2:   PUSH BC
        LD A,C
        CALL entptr
        LD A,(HL)
        OR A
        JR Z,rl_3
        PUSH BC
        PUSH HL
        LD A,(count)
        LD L,A
        LD H,0
        ADD HL,HL
        LD DE,PTR
        ADD HL,DE
        LD DE,(wptr)
        LD (HL),E
        INC HL
        LD (HL),D
        POP HL
        PUSH DE
        PUSH HL
        LD BC,11
        ADD HL,BC
        LD A,(HL)
        AND 0x10
        LD A,2
        JR Z,rl_4
        LD A,1
rl_4:   POP HL
        LD (DE),A
        INC DE
        LD BC,12
        LDIR
        POP HL
        LD DE,RECSZ
        ADD HL,DE
        LD (wptr),HL
        DEC HL
        POP BC
        LD (HL),C
        LD HL,count
        INC (HL)
rl_3:   POP BC
        INC C
        DJNZ rl_2
        RET
rl_set: LD A,NUTL
        JR Z,rl_s1
        LD A,NSET
rl_s1:        LD (count),A
        RET
rl_dir: XOR A
        LD (nosort),A

; the folder the DOS is in (FB45) -> records, long names, sorted
readdir: XOR A
        LD (count),A
        LD (lfnok),A
        LD HL,ENT
        LD (wptr),HL
        CALL forget
        LD A,1
        LD (0xFA3C),A
        CALL D_DIR1
rd_sec: LD HL,0xF800
        LD B,16
rd_ent: LD A,(HL)
        OR A
        JP Z,rd_done
        CP 0xE5
        JP Z,rd_nolf
        PUSH HL
        LD DE,11
        ADD HL,DE
        LD A,(HL)
        POP HL
        LD C,A
        AND 0x3F
        CP 0x0F
        JP Z,rd_long
        LD A,C
        AND 0x0A          ; volume label / hidden
        JP NZ,rd_nolf
        LD A,(HL)
        CP '.'
        JR NZ,rd_keep
        INC HL
        LD A,(HL)
        DEC HL
        CP ' '
        JP Z,rd_nolf      ; the dot entry
rd_keep: LD A,C
        AND 0x10
        LD A,2
        JR Z,rk1
        LD A,(HL)
        CP '.'
        LD A,1
        JR NZ,rk1
        XOR A
rk1:    PUSH HL
        PUSH BC
        LD DE,(wptr)
        LD (DE),A
        PUSH HL
        LD A,(count)
        LD L,A
        LD H,0
        ADD HL,HL
        LD BC,PTR
        ADD HL,BC
        LD (HL),E
        INC HL
        LD (HL),D
        POP HL
        CALL lfnkeep
        INC DE
        LD BC,12
        LDIR              ; name + attr, HL = entry+12
        PUSH HL
        LD BC,0x1A-12
        ADD HL,BC
        LD A,(HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(HL)
        LD (DE),A
        INC DE
        POP HL
        PUSH HL
        LD BC,0x14-12
        ADD HL,BC
        LD A,(HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(HL)
        LD (DE),A
        INC DE
        POP HL
        PUSH HL
        LD BC,0x1C-12
        ADD HL,BC
        LD BC,4
        LDIR              ; size
        POP HL
        LD BC,0x18-12
        ADD HL,BC
        LD BC,2
        LDIR              ; date
        LD A,(count)
        LD (DE),A         ; which long name is its own
        INC DE
        LD (wptr),DE
        POP BC
        POP HL
        LD A,(count)
        INC A
        LD (count),A
        CP MAXENT
        JR Z,rd_done
rd_nolf: XOR A
        LD (lfnok),A
rd_next: LD DE,32
        ADD HL,DE
        DEC B
        JP NZ,rd_ent
        LD A,(0xFA20)     ; follow the chain ourselves: never past its end
        LD B,A
        LD A,(0xFA21)
        INC A
        CP B
        JR Z,rd_clus
        CALL D_NEXT
        JP rd_sec
rd_clus: CALL D_NCLUS
        LD A,(0xFA3C)
        OR A
        JR Z,rd_done
        LD DE,(0xFA28)
        LD HL,(0xFA26)
        CALL D_RDSEC
        JP rd_sec
rd_done: CALL forget
        LD A,(nosort)
        OR A
        RET NZ
        JP sort

; a piece of a long name: 13 letters, last piece first
rd_long: PUSH HL
        PUSH BC
        LD A,(HL)
        BIT 6,A
        JR Z,lo_1
        PUSH AF           ; the last piece: start afresh
        PUSH HL
        LD DE,13
        ADD HL,DE
        LD A,(HL)
        LD (lfnsum),A
        LD HL,lfnbuf
        LD DE,lfnbuf+1
        LD BC,38
        LD (HL),0
        LDIR
        LD A,1
        LD (lfnok),A
        POP HL
        POP AF
lo_1:   AND 0x1F
        DEC A
        CP 3
        JR NC,lo_x        ; only the first 39 letters
        LD E,A
        ADD A,A
        ADD A,E
        ADD A,A
        ADD A,A
        ADD A,E           ; x 13
        LD E,A
        LD D,0
        PUSH HL
        LD HL,lfnbuf
        ADD HL,DE
        EX DE,HL
        POP HL
        LD BC,lopos
        LD A,13
lo_2:   PUSH AF
        PUSH HL
        LD A,(BC)
        INC BC
        ADD A,L
        LD L,A
        LD A,(HL)
        INC HL
        PUSH BC
        LD C,(HL)         ; past the end of the name: FFFF
        INC C
        LD B,A
        XOR A
        CP C
        LD A,B
        POP BC
        JR NZ,lo_3
        XOR A
lo_3:   CP 'a'
        JR C,lo_4
        CP 'z'+1
        JR NC,lo_4
        SUB 32
lo_4:   LD (DE),A
        INC DE
        POP HL
        POP AF
        DEC A
        JR NZ,lo_2
lo_x:   POP BC
        POP HL
        JP rd_next
lopos:  DB 1,3,5,7,9,14,16,18,20,22,24,28,30
lfnkeep: PUSH HL          ; HL = the 8.3 entry: store its long name if the checksum fits
        PUSH DE
        PUSH HL
        LD A,(count)      ; LFN + 32 x count
        LD L,A
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,LFN
        ADD HL,DE
        EX DE,HL
        POP HL
        XOR A
        LD (DE),A
        LD A,(lfnok)
        OR A
        JR Z,lk_x
        XOR A
        LD B,11
lk_1:   RRCA
        ADD A,(HL)
        INC HL
        DJNZ lk_1
        LD HL,lfnsum
        CP (HL)
        JR NZ,lk_x
        LD HL,lfnbuf
        LD BC,32
        LDIR
lk_x:   POP DE
        POP HL
        RET

sort:   LD A,(count)
        CP 2
        RET C
        LD (gap),A
so_pass: LD A,(gap)
        CP 2
        JR C,so_g1
        LD B,A
        SRL A
        SRL A
        JR NZ,so_g0
        INC A
so_g0:  LD C,A
        LD A,B
        SUB C
        LD (gap),A
so_g1:  XOR A
        LD (swapped),A
        LD A,(gap)
        LD C,A
        LD A,(count)
        SUB C
        LD B,A
        LD L,C
        LD H,0
        ADD HL,HL
        LD DE,PTR
        ADD HL,DE
        EX DE,HL          ; HL = &ptr[i], DE = &ptr[i+gap]
so_i:   PUSH BC
        PUSH HL
        PUSH DE
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A
        EX DE,HL          ; DE = rec i
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A            ; HL = rec j
        CALL cmprec
        POP DE
        POP HL
        JR NC,so_ns
        LD A,(DE)
        LD C,(HL)
        LD (HL),A
        LD A,C
        LD (DE),A
        INC HL
        INC DE
        LD A,(DE)
        LD C,(HL)
        LD (HL),A
        LD A,C
        LD (DE),A
        DEC HL
        DEC DE
        LD A,1
        LD (swapped),A
so_ns:  INC HL
        INC HL
        INC DE
        INC DE
        POP BC
        DJNZ so_i
        LD A,(gap)
        CP 1
        JR NZ,so_pass
        LD A,(swapped)
        OR A
        JR NZ,so_pass
        RET
cmprec: LD A,(DE)         ; CY: HL's record goes before DE's
        LD C,A
        LD A,(HL)
        CP C
        RET NZ            ; parent, folders, files
        CP 2
        JR NZ,cr_nm       ; folders always by name
        LD A,(s_so)
        OR A
        JR Z,cr_nm
        PUSH HL
        PUSH DE
        LD BC,22          ; date, high byte
        DEC A
        LD A,2
        JR Z,cr_1
        LD BC,20          ; size, high byte
        LD A,4
cr_1:   ADD HL,BC
        EX DE,HL
        ADD HL,BC
        EX DE,HL
        LD B,A
cr_2:   LD A,(DE)
        CP (HL)
        JR NZ,cr_x        ; newest or biggest first
        DEC HL
        DEC DE
        DJNZ cr_2
        POP DE
        POP HL
cr_nm:  LD B,11
cr_3:   INC HL
        INC DE
        LD A,(DE)
        LD C,A
        LD A,(HL)
        CP C
        RET NZ
        DJNZ cr_3
        OR A
        RET
cr_x:   POP DE
        POP HL
        RET

recptr: PUSH BC           ; A = index -> HL = record
        LD L,A
        LD H,0
        ADD HL,HL
        LD BC,PTR
        ADD HL,BC
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A
        POP BC
        RET
isvz:   PUSH HL           ; Z if extension is VZ
        PUSH BC
        LD BC,9
        ADD HL,BC
        LD A,(HL)
        CP 'V'
        JR NZ,iv_x
        INC HL
        LD A,(HL)
        CP 'Z'
        JR NZ,iv_x
        INC HL
        LD A,(HL)
        CP ' '
iv_x:   POP BC
        POP HL
        RET

; ---------------------------------------------------------------- DECK.CFG
; 2048 bytes: "VZDECK20", 8 settings; 8 recents; 16 favourites. Its sectors are written in place,
; so the card's file table and folders are never touched.
cfgload: XOR A
        LD (cfgok),A
        LD HL,(cfgcl)
        LD DE,(cfgcl+2)
        LD A,H
        OR L
        OR D
        OR E
        JR Z,cl_no
        LD HL,cfgcl
        LD DE,CFG
        LD B,4
        CALL rdsecs
        LD HL,CFG
        LD DE,t_magic
        LD B,8
        CALL cmpn
        JR NZ,cl_no
        LD A,(newdos)
        LD (cfgok),A
        LD A,1
        OR A
        RET
cl_no:  LD HL,CFG
        LD DE,CFG+1
        LD BC,2047
        LD (HL),0
        LDIR
        RET
flushset: LD A,(setd)
        OR A
        RET Z
        XOR A
        LD (setd),A
        LD HL,set
        LD DE,CFG+8
        LD BC,11
        LDIR
        XOR A
cfgsave: LD (sidx),A      ; A = which 512 bytes (0-3) -> Z saved
        LD A,(cfgok)
        OR A
        JR Z,sv_no
        LD HL,cfgcl
        LD DE,0xF800
        LD B,1
        CALL rdsecs
        LD HL,0xF800      ; is this still our file? (the card may have been changed)
        LD DE,t_magic
        LD B,8
        CALL cmpn
        JR NZ,sv_bad
        LD A,(sidx)
        OR A
        JR Z,sv_2
        LD B,A
sv_1:   PUSH BC
        CALL D_NEXT
        POP BC
        DJNZ sv_1
sv_2:   CALL svcopy       ; HL = CFG + 512 x sector, DE = F800, BC = 512
        LDIR
        LD HL,(0xFA26)    ; the sector just read
        LD DE,(0xFA28)
        LD (0xFB06),HL
        LD (0xFB08),DE
        CALL D_WRSEC
        CALL D_READ       ; and is it on the card?
        CALL forget
        CALL svcopy
sv_3:   LD A,(DE)
        CP (HL)
        JR NZ,sv_bad
        INC HL
        INC DE
        DEC BC
        LD A,B
        OR C
        JR NZ,sv_3
        RET
sv_bad: XOR A
        LD (cfgok),A
sv_no:  CALL forget
        OR 1
        RET
svcopy: LD A,(sidx)
        ADD A,A
        ADD A,CFG/256
        LD H,A
        LD L,0
        LD DE,0xF800
        LD BC,512
        RET

mkentry: LD DE,ebuf       ; HL = record in the folder shown -> ebuf. NZ = the path is too long
        INC HL
        LD BC,12
        LDIR
        LD A,(pathlen)
        CP 52
        JR NC,sv_no2
        LD HL,path
        LD BC,52
        LDIR
        LD A,(pathlen)    ; nothing stale after the end, so entries can be compared whole
        LD L,A
        LD H,0
        LD DE,ebuf+12
        ADD HL,DE
        LD C,A
        LD A,52
        SUB C
        LD B,A
mk_1:   LD (HL),0
        INC HL
        DJNZ mk_1
        XOR A
        RET
sv_no2: OR 1
        RET
findent: PUSH BC          ; HL = list, B = entries: is ebuf in it? Z, HL = it
        PUSH HL
        LD DE,ebuf
        LD B,64
fe_1:   LD A,B            ; not the attribute
        CP 53
        JR Z,fe_2
        LD A,(DE)
        CP (HL)
        JR NZ,fe_n
fe_2:   INC HL
        INC DE
        DJNZ fe_1
        POP HL
        POP BC
        XOR A
        RET
fe_n:   POP HL
        LD DE,64
        ADD HL,DE
        POP BC
        DJNZ findent
        OR 1
        RET
addrec: LD HL,CREC        ; ebuf to the top of the recents
        LD B,8
        CALL findent
        JR Z,ar_1
        LD HL,CREC+448    ; new: the oldest drops off
ar_1:   LD DE,CREC
        PUSH HL
        OR A
        SBC HL,DE
        LD B,H
        LD C,L            ; bytes in front of it
        POP HL
        LD A,B
        OR C
        JR NZ,ar_2
        LD A,(CREC)       ; already at the top: nothing to write
        OR A
        RET NZ
        JR ar_3
ar_2:   LD DE,63
        EX DE,HL
        ADD HL,DE
        EX DE,HL          ; DE = its last byte
        DEC HL            ; HL = the last byte in front of it
        LDDR
ar_3:   LD HL,ebuf
        LD DE,CREC
        LD BC,64
        LDIR
        LD A,1
        JP cfgsave

k_fave: LD A,(tab)
        CP 3
        JP NC,keys
        LD A,(count)
        OR A
        JP Z,keys
        LD A,(tab)
        OR A
        JR NZ,kf_ent
        LD A,(cur)
        CALL recptr
        LD A,(HL)
        OR A
        JP Z,keys         ; not ".."
        CALL mkentry
        JR Z,kf_1
        LD HL,t_deep
        JR kf_msg
kf_ent: LD A,(cur)
        CALL getent
kf_1:   LD HL,CFAV
        LD B,16
        CALL findent
        JR Z,kf_del
        LD HL,CFAV
        LD DE,64
        LD B,16
kf_2:   LD A,(HL)
        OR A
        JR Z,kf_add
        ADD HL,DE
        DJNZ kf_2
        LD HL,t_full
        JR kf_msg
kf_add: EX DE,HL
        LD HL,ebuf
        LD BC,64
        LDIR
        LD HL,t_added
        JR kf_sav
kf_del: EX DE,HL          ; DE = the entry: close the gap
        LD HL,CFAV+1024-64
        OR A
        SBC HL,DE
        LD B,H
        LD C,L
        LD HL,64
        ADD HL,DE
        LD A,B
        OR C
        JR Z,kf_3
        LDIR
kf_3:   LD H,D
        LD L,E
        LD B,64
kf_4:   LD (HL),0
        INC HL
        DJNZ kf_4
        LD HL,t_gonef
kf_sav: PUSH HL
        LD A,2
        CALL cfgsave
        LD A,3
        CALL Z,cfgsave
        POP HL
        JR Z,kf_msg
        LD HL,t_nosave
kf_msg: PUSH HL
        LD A,(tab)
        DEC A
        JR NZ,kf_5
        LD A,(cur)
        PUSH AF
        CALL readlist
        POP AF
        LD HL,count
        CP (HL)
        JR C,kf_6
        LD A,(HL)
        OR A
        JR Z,kf_6
        DEC A
kf_6:   CALL setcur
        CALL drawpath
        CALL drawlist
kf_5:   POP HL
        CALL message
        JP keys

; ---------------------------------------------------------------- find
k_find: LD A,(tab)
        CP 3
        JP NC,keys
        LD A,(count)
        OR A
        JP Z,keys
        XOR A
        LD (fdlen),A
fd_draw: CALL message0
        LD HL,t_find
        LD C,0
        CALL puts
        LD HL,fdbuf
        LD A,(fdlen)
        OR A
        JR Z,fd_1
        LD B,A
        CALL putn
fd_1:   LD A,0x8F         ; cursor block
        LD (DE),A
        LD A,(lrows)
        ADD A,2
        CALL rowadr
        LD HL,15
        ADD HL,DE
        EX DE,HL
        LD HL,t_findh
        CALL puts
fd_key: CALL getkey
        OR A
        JR Z,fd_key
        CP 13
        JR Z,fd_end
        CP 5
        JR Z,fd_end
        CP 2
        JR Z,fd_next
        CP ' '
        JR Z,fd_next
        CP 0x3B
        JR Z,fd_del
        CP '0'
        JR C,fd_key
        CP ':'
        JR Z,fd_key
        LD C,A
        LD A,(fdlen)
        CP 8
        JR NC,fd_key
        LD E,A
        INC A
        LD (fdlen),A
        LD D,0
        LD HL,fdbuf
        ADD HL,DE
        LD (HL),C
fd_top: XOR A
        JR fd_go
fd_del: LD A,(fdlen)
        OR A
        JR Z,fd_key
        DEC A
        LD (fdlen),A
        JR fd_top
fd_next: LD A,(cur)
        INC A
fd_go:  CALL search
        JR NZ,fd_draw
        CALL setcur
        CALL drawlist
        CALL drawcnt
        JP fd_draw
fd_end: CALL dirty
        JP keys
search: LD (gap),A        ; from row A, then round from the top: names that start with the letters,
        LD A,(fdlen)      ; then names that have them anywhere. Z, A = row
        OR A
        JR Z,se_no
        LD A,1
        LD (fdmax),A
        CALL se_pass
        RET Z
        LD A,8
        LD (fdmax),A
se_pass: LD A,(count)
        LD B,A
        LD A,(gap)
        LD C,A
se_l:   LD A,(count)
        DEC A
        CP C
        JR NC,se_1
        LD C,0
se_1:   PUSH BC
        LD A,C
        CALL recptr
        INC HL
        LD A,(fdmax)
        LD C,A
se_2:   PUSH HL
        LD DE,fdbuf
        LD A,(fdlen)
        LD B,A
        CALL cmpn
        POP HL
        JR Z,se_y
        INC HL
        DEC C
        JR NZ,se_2
        POP BC
        INC C
        DJNZ se_l
se_no:  OR 1
        RET
se_y:   POP BC
        XOR A
        LD A,C
        RET

; ---------------------------------------------------------------- utilities
NUTL    EQU 7
drawutl: LD HL,t_utl      ; A = row, DE = screen
        CALL nth
        LD A,' '
        CALL putc
        CALL puts
        JP ds_pad
util:   LD A,(cur)        ; the same as pressing its letter
        LD HL,t_utl
        CALL nth
        LD A,(HL)
        JP ks_0
t_utl:  DB "E   VZ-ED TEXT EDITOR",0
        DB "P   PLAY MUSIC",0
        DB "J   JOYSTICK TEST",0
        DB "R   RAM TEST, MEMORY MAP",0
        DB "B   BASIC",0
        DB "C   DOS COMMAND LINE",0
        DB "H   KEYS AND HELP",0
k_vzed: CALL keepcur      ; VZ-ED is the plug-in for .TXT files
        LD HL,newrec
        CALL plugfind
        JP Z,plugrun
        LD HL,t_noed
        CALL message
        JP keys
        ; not a name but 0 and N, so VZ-ED 1.1 starts a new file and comes back here
newrec: DB 2,0,"N",0,0,0,0,0,0,"TXT"
k_music: CALL keepcur     ; a player needs a song, so: to where the songs are
        LD HL,t_look
        CALL message
        LD HL,t_mus
        CALL gopath
        LD HL,t_nomus
        JP NZ,op_lost
        JP op_ed2
t_mus:  DB "/MUSIC/",0
t_noed: DB "NEEDS PLAYTXT.VZ IN SYS",0
t_nomus: DB "NO FOLDER CALLED MUSIC",0

; ---------------------------------------------------------------- setup
NSET    EQU 9
setup:  LD A,(cur)
        LD E,A
        LD D,0
        LD HL,setmax
        ADD HL,DE
        LD B,(HL)
        LD HL,set
        ADD HL,DE
        LD A,(HL)
        INC A
        CP B
        JR Z,su_1
        JR C,su_1
        XOR A
su_1:   LD (HL),A
        CALL touch
        LD A,E
        CP 1
        JR NZ,su_2
        CALL su_row
        CALL tone
        JP keys
su_2:   CP 8
        JR NZ,su_3
        CALL jset
        CALL joyfind
        LD A,8
su_3:   CP 3
        JR Z,su_all
        OR A
        JR Z,su_all
        CALL applyset     ; the split moves at once
        CALL su_row
        JP keys
su_row: LD A,(cur)
        JP draw1
su_all: CALL applyset
        LD A,(cur)
        CALL setcur
        JP rescr

drawset: LD L,A           ; A = row of the setup list, DE = screen
        LD H,0
        PUSH HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        PUSH DE
        LD DE,t_set
        ADD HL,DE
        POP DE
        LD A,' '
        CALL putc
        LD B,14
        CALL putn         ; HL -> its table of values
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A
        EX (SP),HL
        PUSH DE
        LD DE,set
        ADD HL,DE
        POP DE
        LD A,(HL)
        POP HL
        CALL putval2
ds_pad: LD A,E            ; blanks to the end of the row
        AND 31
        RET Z
        LD A,' '
        CALL putc
        JR ds_pad
putval2: CALL nth         ; HL = texts one after another, A = which
        JP puts
nth:    OR A
        RET Z
        PUSH BC
        LD B,A
nt_1:   LD A,(HL)
        INC HL
        OR A
        JR NZ,nt_1
        DJNZ nt_1
        POP BC
        RET
t_set:  DB "COLOURS       "
        DW v_theme
        DB "SOUND OUT     "
        DW v_out
        DB "SORT BY       "
        DW v_sort
        DB "LAYOUT        "
        DW v_lay
        DB "START SCREEN  "
        DW v_onoff
        DB "START IN      "
        DW v_start
        DB "SPLIT LINE    "
        DW v_trim
        DB "COLOUR BANDS  "
        DW v_onoff
        DB "SD PAD SOCKET "
        DW v_pads
v_pads: DB "AS IT WAS",0
        DB "ON (JOY)",0
        DB "OFF (NOJOY)",0
v_theme: DB "DARK GREEN",0
        DB "LIGHT GREEN",0
        DB "DARK RED",0
        DB "LIGHT RED",0
v_out:  DB "SPEAKER",0
        DB "CASSETTE PORT",0
        DB "SPEAKER+CASS.",0
        DB "PRINTER PORT",0
v_sort: DB "NAME",0
        DB "NEWEST FIRST",0
        DB "BIGGEST FIRST",0
v_lay:  DB "ICON TABS",0
        DB "FULL LIST",0
v_onoff: DB "OFF",0
        DB "ON",0
v_start: DB "MAIN FOLDER",0
        DB "LAST FOLDER",0
v_trim: DB "4 LINES UP",0
        DB "3 LINES UP",0
        DB "2 LINES UP",0
        DB "1 LINE UP",0
        DB "AUTOMATIC",0
        DB "1 LINE DOWN",0
        DB "2 LINES DOWN",0
        DB "3 LINES DOWN",0
        DB "4 LINES DOWN",0

; 0.2 s of 880 Hz on the chosen output
tone:   CALL spoff
        LD A,(s_ou)
        LD C,A
        ADD A,A
        LD E,A
        LD D,0
        LD HL,tonetab
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        LD A,C
        CP 3
        JR Z,to_p
        LD A,(lbase)
        LD C,A
        OR E
        LD E,A
        LD A,C
        OR D
        LD D,A
        LD B,176
to_1:   LD A,E
        LD (LATCH),A
        CALL to_d
        LD A,D
        LD (LATCH),A
        CALL to_d
        DJNZ to_1
        LD A,(lbase)
        LD (LATCH),A
        JR to_x
to_p:   LD B,176
to_2:   LD A,E
        OUT (14),A
        CALL to_d
        LD A,D
        OUT (14),A
        CALL to_d
        DJNZ to_2
        XOR A
        OUT (14),A
to_x:   CALL canspl
        RET NZ
        LD A,1
        LD (split),A
        JP vsync
to_d:   LD C,140
to_d1:  DEC C
        JR NZ,to_d1
        RET
tonetab: DB 0x01,0x20, 0x00,0x06, 0x07,0x20, 0x01,0x20

; ---------------------------------------------------------------- joystick test
; The loader has a socket for SNES / NES pads that answers the VZ joystick ports. Port 0x4A turns it on
; (1, BASIC's JOY, and how it powers up) or off (0, NOJOY) for those with the VZ's own joystick interface.
jset:   LD A,(s_jo)
        OR A
        RET Z
        AND 1
        OUT (0x4A),A
        RET
rdpads: IN A,(0x2C)       ; B = pad 1, C = pad 2: 1 up 2 down 4 left 8 right 16 fire 32 arm
        CPL
        AND 0x0F
        LD B,A
        IN A,(0x2E)
        BIT 4,A
        JR NZ,rj_1
        SET 4,B
rj_1:   IN A,(0x2D)
        BIT 4,A
        JR NZ,rj_2
        SET 5,B
rj_2:   IN A,(0x29)
        LD C,A
        IN A,(0x23)
        AND C
        CPL
        AND 0x0F
        LD C,A
        IN A,(0x2B)
        BIT 4,A
        JR NZ,rj_3
        SET 4,C
rj_3:   IN A,(0x27)
        BIT 4,A
        RET NZ
        SET 5,C
        RET
jtest:  LD SP,0xFFFF
        LD A,(lastkey)    ; the key that got us here is not a command
        LD (jkey),A
        CALL keepcur
        CALL spoff
        CALL tcls
        CALL canspl
        JR NZ,jt_0
        LD A,1
        LD (split),A
        CALL vsync
jt_0:   LD HL,t_jt        ; the 12 lines of text
        LD B,0
jt_1:   PUSH BC
        PUSH HL
        LD A,B
        CALL rowadr
        POP HL
        LD C,0x40
        LD A,B
        OR A
        JR Z,jt_2
        CP 11
        JR Z,jt_2
        LD C,0
jt_2:   CALL puts
        INC HL
        POP BC
        INC B
        LD A,B
        CP 12
        JR NZ,jt_1
        CALL canspl       ; the two pads, empty
        JR NZ,jt_new
        LD HL,VRAM
        LD DE,VRAM+1
        LD BC,511
        LD (HL),0
        LDIR
        LD HL,VRAM
        CALL jt_bar
        LD HL,VRAM+480
        CALL jt_bar
        LD HL,VRAM+195    ; the middle of each cross
        CALL jt_mid
        LD HL,VRAM+211
        CALL jt_mid
jt_new: LD HL,jn          ; start counting afresh
        LD DE,jn+1
        LD BC,10
        LD (HL),0
        LDIR
        LD HL,0xFFFF
        LD (jheld),HL
        LD A,10
        CALL rowadr
        CALL clrrow
        LD C,0
        LD HL,t_jset
        CALL puts
        LD A,(s_jo)
        LD HL,v_pads
        CALL putval2
jt_l:   CALL vsync
        CALL rdpads
        LD D,B
        LD E,C
        LD HL,0           ; changes of pad 1, pad 2 in the next few thousandths of a second
        LD A,50
jt_3:   PUSH AF
        CALL rdpads
        LD A,B
        CP D
        JR Z,jt_4
        INC H
        LD D,B
jt_4:   LD A,C
        CP E
        JR Z,jt_5
        INC L
        LD E,C
jt_5:   POP AF
        DEC A
        JR NZ,jt_3
        LD (jn),DE        ; (pad 2, pad 1)
        LD A,H            ; three changes or more: no thumb does that
        LD BC,jflk+1
        CALL jt_cnt
        LD A,L
        DEC BC
        CALL jt_cnt
        LD HL,jtime
        LD A,(HL)
        CP 64
        JR NC,jt_6
        INC (HL)
jt_6:   LD A,1
        CALL jt_one
        XOR A
        CALL jt_one
        LD A,5            ; the ports themselves
        CALL rowadr
        LD C,0
        LD HL,6
        ADD HL,DE
        EX DE,HL
        IN A,(0x2E)
        CALL jt_hex
        IN A,(0x2D)
        CALL jt_hex
        IN A,(0x2C)
        CALL jt_hex
        LD A,E
        ADD A,4
        LD E,A
        LD A,(jflk+1)
        CALL pr3
        LD A,6
        CALL rowadr
        LD C,0
        LD HL,6
        ADD HL,DE
        EX DE,HL
        IN A,(0x2B)
        CALL jt_hex
        IN A,(0x27)
        CALL jt_hex
        IN A,(0x29)
        CALL jt_hex
        LD A,E
        ADD A,4
        LD E,A
        LD A,(jflk)
        CALL pr3
        CALL sc_kb        ; the keyboard only
        LD HL,jkey
        CP (HL)
        LD (HL),A
        JP Z,jt_l
        CP 'X'
        JR Z,jt_x
        CP 'R'
        JP Z,jt_new
        LD B,1
        CP 'J'
        JR Z,jt_set
        INC B
        CP 'N'
        JP NZ,jt_l
jt_set: LD A,B
        LD (s_jo),A
        CALL touch
        CALL jset
        LD A,(jkey)
        PUSH AF
        LD B,5
jt_s1:  PUSH BC
        CALL vsync
        POP BC
        DJNZ jt_s1
        POP AF
        JP jt_new
jt_x:   LD (lastkey),A
        CALL joyfind
        JP rescr
jt_cnt: CP 3
        RET C
        LD A,(BC)
        INC A
        RET Z
        LD (BC),A
        RET
jt_hex: CALL prhex
        LD A,E
        ADD A,4
        LD E,A
        RET
jt_bar: LD B,32
jb_1:   LD (HL),0xFF
        INC HL
        DJNZ jb_1
        RET
jt_mid: LD DE,32
        LD B,4
jm_1:   LD (HL),0x55
        ADD HL,DE
        DJNZ jm_1
        RET

jt_one: LD (jpad),A       ; A = 1 for pad 1, 0 for pad 2: remember, draw, judge
        LD E,A
        LD D,0
        LD HL,jn
        ADD HL,DE
        LD A,(HL)
        LD C,A            ; C = held now
        INC HL
        INC HL
        OR (HL)
        LD (HL),A
        LD B,A            ; B = ever
        INC HL
        INC HL
        LD A,(HL)
        AND C
        LD (HL),A
        INC HL
        INC HL
        LD A,C
        AND 3
        CP 3
        JR Z,jo_1
        LD A,C
        AND 12
        CP 12
        JR NZ,jo_2
jo_1:   LD (HL),1
jo_2:   CALL canspl
        JR NZ,jo_tr
        LD HL,jparts      ; colour the controls: waiting, tried, held
        LD A,6
jo_3:   PUSH AF
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,(jpad)
        OR A
        JR NZ,jo_4
        LD A,E
        ADD A,16
        LD E,A
jo_4:   LD A,(HL)         ; its bit
        INC HL
        PUSH AF
        AND C
        LD A,0xFF
        JR NZ,jo_5
        POP AF
        PUSH AF
        AND B
        LD A,0xAA
        JR NZ,jo_5
        LD A,0x55
jo_5:   EX AF,AF'
        POP AF
        LD A,(HL)         ; width
        INC HL
        PUSH BC
        PUSH HL
        LD C,A
        LD B,(HL)         ; height
        EX DE,HL
        EX AF,AF'
jo_6:   PUSH HL
        LD E,C
jo_7:   LD (HL),A
        INC HL
        DEC E
        JR NZ,jo_7
        POP HL
        LD DE,32
        ADD HL,DE
        DJNZ jo_6
        POP HL
        POP BC
        INC HL
        POP AF
        DEC A
        JR NZ,jo_3
jo_tr:  LD A,(jpad)       ; the trace: 25 fields of history
        XOR 1
        ADD A,2
        PUSH BC
        CALL rowadr
        LD HL,6
        ADD HL,DE
        LD D,H
        LD E,L
        INC HL
        LD BC,25
        LDIR
        POP BC
        LD A,C
        LD C,0
        LD HL,t_ltr
        OR A
        JR Z,jo_9
        LD B,6
jo_8:   INC HL
        SRL A
        JR NC,jo_a
        OR A              ; more than one: *
        JR Z,jo_9
        LD HL,t_ltr+7
        JR jo_9
jo_a:   DJNZ jo_8
jo_9:   LD A,(HL)
        CALL putc
        LD A,(jpad)       ; the verdict
        LD E,A
        LD D,0
        LD HL,jheld
        ADD HL,DE
        LD A,(HL)
        AND 0x0F
        CP 0x0F
        LD A,1
        JR Z,jv_x
        LD C,(HL)         ; C = never let go
        INC HL
        INC HL
        LD B,(HL)         ; B = opposites
        INC HL
        INC HL
        LD A,(HL)
        CP 10
        LD A,4
        JR NC,jv_x
        LD A,B
        OR A
        LD A,2
        JR NZ,jv_x
        LD A,C
        OR A
        JR Z,jv_1
        LD A,(jtime)
        CP 40
        LD A,3
        JR NC,jv_x
jv_1:   LD HL,jseen
        ADD HL,DE
        LD A,(HL)
        OR A
        JR Z,jv_x
        CP 0x3F
        LD A,6
        JR Z,jv_x
        LD A,5
jv_x:   LD L,A            ; x 26
        LD H,0
        ADD HL,HL
        LD D,H
        LD E,L
        ADD HL,HL
        ADD HL,HL
        PUSH HL
        ADD HL,DE
        POP DE
        PUSH DE
        ADD HL,DE
        ADD HL,DE
        POP DE
        LD DE,t_jv
        ADD HL,DE
        PUSH HL
        LD A,(jpad)
        XOR 1
        ADD A,8
        CALL rowadr
        LD HL,7
        ADD HL,DE
        EX DE,HL
        POP HL
        LD C,0
        JP puts
jparts: DW 0x7043         ; where, its bit, width in bytes, height
        DB 1,1,4
        DW 0x7143
        DB 2,1,4
        DW 0x70C1
        DB 4,2,4
        DW 0x70C4
        DB 8,2,4
        DW 0x70A8
        DB 32,3,6
        DW 0x70AC
        DB 16,3,6
t_ltr:  DB "-UDLRFA*"
t_jt:   DB "  PAD 1 ARM FIRE  PAD 2 ARM FIRE",0
        DB "TRY EVERY DIRECTION AND BUTTON",0
        DB "PAD 1 --------------------------",0
        DB "PAD 2 --------------------------",0
        DB 0
        DB "1: 2E=   2D=   2C=   NOISE",0
        DB "2: 2B=   27=   29=   NOISE",0
        DB 0
        DB "PAD 1:",0
        DB "PAD 2:",0
        DB 0
        DB "J:JOY N:NOJOY R:RESTART X:BACK  ",0
t_jset: DB "SD PAD SOCKET: ",0
t_jv:   DB "NOTHING PRESSED YET      ",0
        DB "NOT THERE: ALL READS ON  ",0
        DB "OPPOSITES PRESSED AT ONCE",0
        DB "SOMETHING IS STUCK ON    ",0
        DB "NOISY: WIRING OR A CLASH ",0
        DB "GOOD SO FAR, KEEP GOING  ",0
        DB "ALL 6 CONTROLS WORK      ",0

; ---------------------------------------------------------------- RAM test and memory map
; Each piece of memory is put aside, tested and put back, so nothing is lost: not the DOS, not this
; program, not the stack. The part that does it (kern) runs from a copy at KCOPY, and from here while
; KCOPY itself is tested. Port 0x37: bit 0 DOS RAM (not the loader's ROM) at 4000, bit 1 which 10K of it,
; bit 2 which bank of upper RAM (B800 up; 9000 up on a VZ200). VZ-DECK lives with 1.
KCOPY   EQU 0x7D60        ; the music player's variables, unused here
KBUF    EQU 0x7E80
KBUF2   EQU 0x7F00
kern:   OUT (0x37),A      ; HL = memory, DE = buffer, BC = IXH = length, IYL = first value, IYH = 2
        LDIR              ; HL' = memory, C' = step, DE' = 0.  Back: E = bad bits, D = low byte of the first
        EXX
kn_1:   DB 0xDD
        LD B,H            ; IXH
        DB 0xFD
        LD A,L            ; IYL
kn_2:   LD (HL),A
        ADD A,C
        INC L
        DJNZ kn_2
        LD A,L
        DB 0xDD
        SUB H
        LD L,A
        DB 0xDD
        LD B,H
        DB 0xFD
        LD A,L
kn_3:   CP (HL)
        JR NZ,kn_5
kn_4:   ADD A,C
        INC L
        DJNZ kn_3
        LD A,L
        DB 0xDD
        SUB H
        LD L,A
        LD A,C            ; again with every bit the other way round
        NEG
        LD C,A
        DB 0xFD
        LD A,L
        CPL
        DB 0xFD
        LD L,A
        DB 0xFD
        DEC H
        JR NZ,kn_1
        EXX
        DEC HL
        DEC DE
        EX DE,HL
        LD B,0
        DB 0xDD
        LD C,H
        LDDR
        LD A,1
        OUT (0x37),A
        EXX
        RET
kn_5:   DB 0xDD
        LD L,A            ; IXL
        XOR (HL)
        INC E
        DEC E
        JR NZ,kn_6
        LD D,L
kn_6:   OR E
        LD E,A
        DB 0xDD
        LD A,L
        JR kn_4
; Z if (HL) with port value B and (DE) with port value C are the same byte of memory
kalias: DI
        LD A,B
        OUT (0x37),A
        LD A,(HL)
        DB 0xDD
        LD L,A
        LD A,C
        OUT (0x37),A
        LD A,(DE)
        DB 0xDD
        LD H,A
        LD A,B
        OUT (0x37),A
        LD (HL),0
        LD A,C
        OUT (0x37),A
        LD A,0xFF
        LD (DE),A
        LD A,B
        OUT (0x37),A
        LD A,(HL)
        DB 0xFD
        LD L,A
        LD A,C
        OUT (0x37),A
        DB 0xDD
        LD A,H
        LD (DE),A
        LD A,B
        OUT (0x37),A
        DB 0xDD
        LD A,L
        LD (HL),A
        LD A,1
        OUT (0x37),A
        DB 0xFD
        LD A,L
        INC A
        RET
kend:
alias   EQU KCOPY+kalias-kern

ramtest: LD SP,0xFFFF
        LD A,(lastkey)
        LD (jkey),A
        CALL keepcur
        CALL spoff
        CALL tcls
        LD HL,kern
        LD DE,KCOPY
        LD BC,kend-kern
        LDIR
        LD HL,0x9000      ; does the bank switch reach down to 9000? Only on a VZ200
        LD D,H
        LD E,L
        LD BC,0x0105
        CALL alias
        LD HL,rt300
        JR Z,rt_1
        LD HL,rt200
rt_1:   LD (rtab),HL
        LD HL,(flines)    ; a field leaves time for 128 bytes, or 64 on a short one
        LD DE,0-300
        ADD HL,DE
        LD A,128
        JR C,rt_2
        LD A,64
rt_2:   LD (r_len),A
        XOR A
        LD (r_view),A
        CALL canspl
        JR NZ,rt_new
        LD A,1
        LD (split),A
        CALL vsync
rt_new: LD SP,0xFFFF      ; ---- from the start
        XOR A
        LD (r_pass),A
        LD (r_flt),A
        LD HL,VRAM
        CALL rt_clr
        LD HL,SHAD
        CALL rt_clr
        LD HL,(rtab)      ; the words of the 128K view: 12 pointers after the table
        LD DE,54
        ADD HL,DE
        LD B,0
rt_w1:  LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        PUSH HL
        PUSH BC
        PUSH DE
        LD A,B
        LD C,0x40
        OR A
        JR Z,rt_w2
        CP 11
        JR Z,rt_w2
        LD C,0
rt_w2:  CALL rt_rb
        POP HL
        CALL puts
        POP BC
        POP HL
        INC B
        LD A,B
        CP 12
        JR NZ,rt_w1
        LD HL,t_rax
        LD C,0x40
        CALL rt_row
        LD A,(split)
        OR A
        JR Z,rt_4
        LD HL,VRAM+480    ; a mark every 4K
        CALL rt_ho
        LD B,16
rt_3:   LD (HL),0xC0
        INC L
        INC L
        DJNZ rt_3
        LD HL,VRAM        ; the 128K: four strips of 32K, striped until known to be in reach
        LD A,(r_view)
        XOR 1
        CALL rt_h1
        LD C,16
rt_f1:  LD A,C            ; every fourth row is a gap
        DEC A
        AND 3
        LD A,0x44
        JR NZ,rt_f2
        XOR A
rt_f2:  LD B,32
rt_f3:  LD (HL),A
        INC HL
        DJNZ rt_f3
        DEC C
        JR NZ,rt_f1
rt_4:   XOR A             ; the areas: address, name, size; and where they are on the map
rt_5:   CALL rt_load
        LD A,(r_idx)
        ADD A,2
        CALL rt_ra
        LD C,0
        LD A,(r_hi)
        CALL prhex
        XOR A
        CALL prhex
        LD A,' '
        CALL putc
        PUSH DE
        LD A,(r_idx)      ; x 11
        LD E,A
        LD D,0
        LD H,D
        LD L,E
        ADD HL,HL
        ADD HL,HL
        ADD HL,DE
        ADD HL,HL
        ADD HL,DE
        LD DE,t_rnm
        ADD HL,DE
        POP DE
        LD B,11
        CALL putn
        LD A,(r_pg)
        RRCA
        RRCA
        AND 63
        CALL pr3
        LD A,'K'
        CALL putc
        LD A,' '
        CALL putc
        LD A,(r_bits)
        LD HL,t_rno
        OR A
        LD B,11
        CALL Z,putn
        LD A,(r_lay)
        CP 2
        JR Z,rt_8
        LD A,(r_bits)
        OR A
        LD A,0x55         ; RAM, not tested yet
        JR NZ,rt_6
        LD A,0x44         ; not RAM
rt_6:   LD HL,(r_hi)      ; L = first page, H = how many
        LD C,L
        LD B,H
rt_7:   PUSH BC
        PUSH AF
        CALL mpix
        POP AF
        POP BC
        INC C
        DJNZ rt_7
rt_8:   LD A,(r_idx)
        INC A
        CP 9
        JR NZ,rt_5

rt_pass: LD HL,r_pass     ; ---- once through everything, for ever
        INC (HL)
        LD A,11
        CALL rt_ra
        LD C,0x40
        LD HL,t_rps
        CALL puts
        LD A,(r_pass)
        CALL pr3
        LD HL,t_rhl
        CALL puts
        LD A,(r_pass)
        DEC A
        LD HL,t_rgo
        CALL Z,rt_msg
        XOR A
rt_9:   CALL rt_load
        LD A,(r_bits)
        OR A
        JR NZ,rt_a
        LD A,(r_pass)     ; a ROM: add it up, the first time
        DEC A
        JR NZ,rt_b
        LD A,(r_idx)
        CP 2
        CALL C,rt_rom
        JR rt_b
rt_a:   CALL rt_ram
rt_b:   LD A,(r_idx)
        INC A
        CP 9
        JR NZ,rt_9
        LD A,(r_flt)
        OR A
        JR NZ,rt_pass
        LD HL,t_rbk       ; are the banks really different memory?
        LD A,4
rt_c:   PUSH AF
        CALL rt_get4
        PUSH HL
        LD H,D
        LD L,0
        LD D,E
        LD E,L
        CALL alias
        POP HL
        JR Z,rt_d
        POP AF
        DEC A
        JR NZ,rt_c
        LD HL,(rtab)
        LD DE,78          ; the verdict follows the table
        ADD HL,DE
        CALL rt_msg
        JP rt_pass
rt_d:   POP AF
        LD A,1
        LD (r_flt),A
        LD HL,t_rsh
        CALL rt_msg
        JP rt_pass
rt_get4: LD D,(HL)
        INC HL
        LD E,(HL)
        INC HL
        LD B,(HL)
        INC HL
        LD C,(HL)
        INC HL
        RET

rt_row: XOR A             ; HL = text for the top line of text
        CALL rt_ra
        JP puts
rt_rb:  PUSH HL           ; A = row -> DE in the 128K view
        CALL rowadr
        LD A,(r_view)
        XOR 1
        JR rt_r1
rt_ra:  PUSH HL           ; A = row -> DE in the map view
        CALL rowadr
        LD A,(r_view)
rt_r1:  OR A
        JR Z,rt_r2
        LD A,D
        ADD A,SHAD/256-0x70
        LD D,A
rt_r2:  POP HL
        RET
rt_ho:  LD A,(r_view)     ; HL = VRAM address -> where the map view has it
rt_h1:  OR A
        RET Z
        LD A,H
        ADD A,SHAD/256-0x70
        LD H,A
        RET
rt_clr: PUSH HL           ; a view: no graphics, blank text
        LD D,H
        LD E,L
        INC DE
        LD BC,895
        LD A,(inv)
        OR 0x20
        LD (HL),A
        LDIR
        POP HL
        LD A,(split)
        OR A
        RET Z
        LD D,H
        LD E,L
        INC DE
        LD BC,511
        LD (HL),0
        LDIR
        RET
rt_sw:  LD HL,r_view      ; the other view: swap them
        LD A,(HL)
        XOR 1
        LD (HL),A
        LD HL,VRAM
        LD DE,SHAD
        LD BC,0x8004      ; 3.5 x 256
rt_s1:  LD A,(DE)
        PUSH AF
        LD A,(HL)
        LD (DE),A
        POP AF
        LD (HL),A
        INC HL
        INC DE
        DJNZ rt_s1
        DEC C
        JR NZ,rt_s1
        RET
rt_msg: LD A,1            ; HL = text for the message line
        CALL rt_ra
        CALL clrrow
        LD C,0
        JP puts
rt_load: LD (r_idx),A
        ADD A,A           ; x 6
        LD E,A
        ADD A,A
        ADD A,E
        LD E,A
        LD D,0
        LD HL,(rtab)
        ADD HL,DE
        LD DE,r_hi
        LD BC,6
        LDIR
        XOR A
        LD (r_acc),A
        LD (r_cell),A
        LD (r_cbad),A
        LD (r_rbad),A
        RET
rt_tick: LD A,(split)     ; before each piece: the next field, and a look at the keys
        OR A
        CALL NZ,vsync
rt_key: CALL sc_kb
        LD HL,jkey
        CP (HL)
        LD (HL),A
        RET Z
        CP ' '
        JP Z,rt_new
        CP 'M'
        JR Z,rt_sw
        CP 'X'
        RET NZ
        LD SP,0xFFFF
        JP jt_x
rt_col: LD A,(r_idx)      ; A = column -> DE on this area's line
        ADD A,2
        PUSH BC
        CALL rt_ra
        POP BC
        LD L,B
        LD H,0
        ADD HL,DE
        EX DE,HL
        RET

rt_rom: LD H,0xDF
        CALL rt_wait
        LD A,(r_hi)
        LD H,A
        LD L,0
        LD D,L
        LD E,L
        LD A,(r_pg)
        LD B,A
rr_1:   PUSH BC
        PUSH HL
        PUSH DE
        CALL rt_tick
        POP DE
        POP HL
        DI
        LD A,(r_map)
        OUT (0x37),A
rr_2:   LD A,(HL)
        ADD A,E
        LD E,A
        JR NC,rr_3
        INC D
rr_3:   INC L
        JR NZ,rr_2
        INC H
        LD A,1
        OUT (0x37),A
        PUSH HL
        PUSH DE
        CALL rt_bar
        POP DE
        POP HL
        POP BC
        DJNZ rr_1
        PUSH DE
        LD B,21
        CALL rt_col
        LD C,0
        LD HL,t_rsm
        LD A,(r_idx)
        OR A
        JR NZ,rr_5
        LD A,(294)       ; "V2.1" in the ROM's sign-on message
        AND 0x7F
        CP 'V'
        JR NZ,rr_5
        LD HL,294
        LD B,4
rr_4:   LD A,(HL)
        AND 0x7F
        CALL putc
        INC HL
        DJNZ rr_4
        POP HL            ; the sum
        PUSH HL
        LD BC,0-ROMSUM
        ADD HL,BC
        LD A,H
        OR L
        LD C,0
        JR NZ,rr_6
        POP HL
        LD HL,t_rv2
        JP puts
rr_6:   LD A,' '
        CALL putc
        JR rr_7
rr_5:   CALL puts
rr_7:   POP HL
        LD A,H
        CALL prhex
        LD A,L
        CALL prhex
        LD HL,t_rsp
        JP puts
rt_wait: LD A,H           ; the bar: 8 blocks
        PUSH AF
        LD B,21
        CALL rt_col
        POP AF
        LD B,8
rw_1:   LD (DE),A
        INC DE
        DJNZ rw_1
        LD C,0
        LD HL,t_rs3
        JP puts
rt_bar: LD A,10           ; one more page is done
        CALL rt_rb
        PUSH DE
        LD A,1            ; the message line, for the 128K view too
        CALL rt_ra
        EX DE,HL
        POP DE
        LD BC,32
        LDIR
        LD HL,r_acc
        LD A,(HL)
        ADD A,8
        LD (HL),A
rb_1:   LD A,(r_pg)
        LD B,A
        LD A,(r_acc)
        SUB B
        RET C
        LD (r_acc),A
        LD A,(r_cell)
        ADD A,21
        LD B,A
        CALL rt_col
        LD HL,r_cell
        INC (HL)
        LD HL,r_cbad
        LD A,(HL)
        LD (HL),0
        OR A
        LD A,0xEF
        JR Z,rb_2
        LD A,0xFF
rb_2:   LD (DE),A
        JR rb_1

rt_ram: LD H,0xDF
        CALL rt_wait
        LD A,(r_hi)
        LD H,A
        LD L,0
        LD A,(r_pg)
        LD B,A
ra_1:   PUSH BC           ; ---- a page
        LD C,H
        LD A,0xFF
        CALL mpix
        PUSH BC           ; B = 1: it was bad before
        XOR A
        LD (r_pbad),A
ra_2:   PUSH HL           ; ---- a piece of it
        CALL rt_tick
        POP HL
        CALL rt_piece
        LD A,E
        OR A
        CALL NZ,rt_bad
        LD A,(r_len)
        ADD A,L
        LD L,A
        JR NZ,ra_2
        POP BC
        LD C,H
        LD A,(r_pbad)
        OR B
        LD A,0xAA
        CALL Z,mpix
        PUSH HL
        CALL rt_bar
        POP HL
        INC H
        POP BC
        DJNZ ra_1
        LD A,(r_rbad)
        OR A
        JR NZ,ra_no
        CALL rt_tick      ; ---- the address lines: does any pair of addresses share a byte?
        LD HL,1
        LD (r_bit),HL
        LD A,(r_bits)
        LD B,A
ra_3:   PUSH BC
        LD A,(r_base)
        LD H,A
        LD L,0
        LD DE,(r_bit)
        LD A,D
        OR H
        LD D,A
        LD A,(r_map)
        LD B,A
        LD C,A
        CALL alias
        POP BC
        JR Z,ra_ln
        LD HL,(r_bit)
        ADD HL,HL
        LD (r_bit),HL
        DJNZ ra_3
        LD HL,t_rok
        JR ra_st
ra_ln:  LD A,(r_bits)
        SUB B
        PUSH AF
        LD HL,r_flt
        LD A,(HL)
        OR A
        JR NZ,ra_l2
        INC (HL)
        LD HL,t_rln
        CALL rt_msg
        POP AF
        CALL pr2
        LD HL,t_rl2
        CALL puts
        LD A,(r_hi)
        CALL prhex
        XOR A
        CALL prhex
        JR ra_no
ra_l2:  POP AF
ra_no:  LD HL,t_rbd
ra_st:  PUSH HL
        LD B,30
        CALL rt_col
        POP HL
        LD C,0
        JP puts

rt_piece: PUSH HL         ; test r_len bytes at HL -> E = bad bits, D = low byte of the first bad address
        DI
        PUSH HL
        EXX
        POP HL
        LD DE,0
        LD C,0x35
        EXX
        LD A,(r_len)
        LD C,A
        LD B,0
        DB 0xDD
        LD H,A
        LD A,(r_pass)     ; other values every time
        ADD A,H
        ADD A,L
        DB 0xFD
        LD L,A
        DB 0xFD
        LD H,2
        LD DE,KBUF2
        LD A,H
        CP KCOPY/256
        JR Z,rp_1
        CP KBUF/256
        JR Z,rp_1
        LD DE,KBUF
        LD A,(r_map)
        CALL KCOPY
        POP HL
        RET
rp_1:   LD A,(r_map)
        CALL kern
        POP HL
        RET
rt_bad: PUSH HL           ; H = page, D = low byte, E = bad bits
        LD A,1
        LD (r_pbad),A
        LD (r_cbad),A
        LD (r_rbad),A
        LD A,(r_flt)
        OR A
        JR NZ,rx_x
        INC A
        LD (r_flt),A
        PUSH DE
        PUSH HL
        LD HL,t_rba
        CALL rt_msg
        POP HL
        LD A,H
        CALL prhex
        POP HL            ; H = low byte, L = bits
        LD A,H
        PUSH HL
        CALL prhex
        LD A,(r_base)     ; 4000 and C000 have banks
        AND 0x7F
        CP 0x40
        JR NZ,rx_1
        LD HL,t_rbn
        CALL puts
        LD A,(r_lay)
        ADD A,'0'
        CALL putc
rx_1:   LD HL,t_rbi
        CALL puts
        POP HL
        LD B,8
rx_2:   RLC L
        LD A,'0'
        JR NC,rx_3
        INC A
rx_3:   CALL putc
        DJNZ rx_2
rx_x:   POP HL
        RET

mpix:   LD (r_col),A      ; page C of the map in colour A (55, AA, FF) -> B = 1 if it was orange
        LD B,0
        LD A,(split)
        OR A
        RET Z
        PUSH HL
        PUSH DE
        CALL bpix
        LD A,(r_lay)      ; a page is a bar 1 wide and 3 high: two to a column, 4K to 8 columns
        ADD A,0x70
        LD H,A
        CALL rt_ho
        LD A,C
        RRCA
        RRCA
        RRCA
        AND 31
        ADD A,32
        BIT 0,C
        JR Z,mx_1
        ADD A,96
mx_1:   LD L,A
        LD A,C
        RRCA
        CALL mbar
        POP DE
        POP HL
        RET
mbar:   AND 3             ; A = column 0-3 in the byte at HL: 3 rows in r_col; B = 1 if it was orange
        LD B,A
        INC B
        LD A,3
mx_2:   RRCA
        RRCA
        DJNZ mx_2
        LD D,A
        AND (HL)
        CP D
        LD E,0
        JR NZ,mx_3
        INC E
mx_3:   PUSH BC
        LD B,3
mx_4:   LD A,(r_col)
        AND D
        LD C,A
        LD A,D
        CPL
        AND (HL)
        OR C
        LD (HL),A
        LD A,L
        ADD A,32
        LD L,A
        DJNZ mx_4
        POP BC
        LD B,E
        RET
bpix:   LD A,(r_base)     ; only the loader's RAM: tried from 4000 or C000
        AND 0x7F
        CP 0x40
        RET NZ
        LD A,(r_lay)      ; strips 0 and 1: DOS RAM, 2 and 3: upper RAM
        LD H,A            ; the strip starts at 128 x its number
        LD A,C
        SUB 0x40
        LD E,A            ; 32K blocks: DOS RAM from its start, upper RAM as addresses 0000-7FFF
        LD A,(r_base)
        RLCA
        LD D,0x70
        JR NC,bx_1
        INC D
        LD A,C
        AND 0x7F
        LD E,A
bx_1:   LD A,H
        RRCA              ; 128 for the odd strips
        LD L,A
        LD A,E
        RRCA
        RRCA
        AND 31
        ADD A,L
        LD L,A
        LD H,D
        LD A,(r_view)
        XOR 1
        CALL rt_h1
        LD A,E
        JP mbar

; first page, pages, port 0x37, strip of the map, address lines (0 = not RAM), where to try them
rt300:  DB 0x00,64,1,0,0,0
        DB 0x40,40,0,2,0,0
        DB 0x40,40,1,0,14,0x40
        DB 0x40,40,3,1,14,0x40
        DB 0x68,8,1,0,0,0
        DB 0x70,8,1,0,11,0x70
        DB 0x78,64,1,0,14,0x80
        DB 0xB8,72,1,0,14,0xC0
        DB 0xB8,72,5,1,14,0xC0
        DW t_b0,t_b13,t_b2,t_b3,t_b4,t_b53,t_b63,t_b73,t_b8,t_b9,t_b10,t_b11
        DB "VZ300: ALL 74K OF RAM IS GOOD",0
rt200:  DB 0x00,64,1,0,0,0
        DB 0x40,40,0,2,0,0
        DB 0x40,40,1,0,14,0x40
        DB 0x40,40,3,1,14,0x40
        DB 0x68,8,1,0,0,0
        DB 0x70,8,1,0,11,0x70
        DB 0x78,24,1,0,12,0x80
        DB 0x90,112,1,0,14,0xC0
        DB 0x90,112,5,1,14,0xC0
        DW t_b0,t_b12,t_b2,t_b3,t_b4,t_b52,t_b62,t_b72,t_b8,t_b9,t_b10,t_b11
        DB "VZ200: ALL 84K OF RAM IS GOOD",0
t_b0:   DB "LOADER 128K: WHAT THE VZ CAN SEE",0
t_b13:  DB "VZ300 REACHES 56K, 72K HIDDEN",0
t_b12:  DB "VZ200 REACHES 76K, 52K HIDDEN",0
t_b2:   DB "STRIP         AT   REACH  HIDDEN",0
t_b3:   DB "1 DOS RAM 0   4000   10K     22K",0
t_b4:   DB "2 DOS RAM 1   4000   10K     22K",0
t_b53:  DB "3 UPPER RAM 0 B800   18K     14K",0
t_b63:  DB "4 UPPER RAM 1 B800   18K     14K",0
t_b52:  DB "3 UPPER RAM 0 9000   28K      4K",0
t_b62:  DB "4 UPPER RAM 1 9000   28K      4K",0
t_b73:  DB "TOTAL                56K     72K",0
t_b72:  DB "TOTAL                76K     52K",0
t_b8:   DB "STRIPED: RAM THE VZ CANNOT REACH",0
t_b9:   DB "(NOT TESTED, NOT A FAULT)",0
t_b10:  DB 0
t_b11:  DB "M:MEMORY MAP  SPACE:NEW  X:BACK ",0
t_rbk:  DB 0x40,0x40,1,3  ; page, page, port value, port value
        DB 0xC0,0xC0,1,5
        DB 0x40,0xC0,1,1
        DB 0x40,0xC0,3,5
t_rnm:  DB "BASIC ROM  "
        DB "LOADER ROM "
        DB "DOS RAM 0  "
        DB "DOS RAM 1  "
        DB "KEYS, SOUND"
        DB "VIDEO RAM  "
        DB "VZ RAM     "
        DB "UPPER RAM 0"
        DB "UPPER RAM 1"
t_rax:  DB "0 1 2 3 4 5 6 7 8 9 A B C D E F ",0
t_rno:  DB "NOT RAM    "
t_rgo:  DB "TESTING...",0
t_rps:  DB "PASS",0
t_rhl:  DB " SPACE:NEW M:128K X:BACK ",0
t_rv2:  DB "     OK",0
t_rsm:  DB "SUM ",0
t_rs3:  DB " "
t_rsp:  DB "  ",0
t_rok:  DB "OK",0
t_rbd:  DB "NO",0
t_rba:  DB "BAD ",0
t_rbn:  DB " BANK ",0
t_rbi:  DB " BITS ",0
t_rln:  DB "ADDRESS LINE A",0
t_rl2:  DB " FAULT AT ",0
t_rsh:  DB "THE RAM BANKS ARE NOT SEPARATE",0
ROMSUM  EQU 0x7633        ; BASIC V2.1

; ---------------------------------------------------------------- start-up screen
bootscr: CALL tcls
        LD A,(s_th)
        RRCA
        JR NC,bp_x        ; dark: they show up as they are
        LD C,0x80         ; the paper's own colour (this screen is green in every scheme)
        LD DE,VRAM
        LD HL,t_pan
        CALL bp_row
        LD B,5
bp_2:   PUSH BC
        LD HL,t_pan+3
        CALL bp_row
        POP BC
        DJNZ bp_2
        CALL bp_row       ; HL is at the last three
bp_x:
        LD HL,stripes
        LD B,5
bs_1:   LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,(HL)
        INC HL
        LD C,(HL)
        INC HL
        PUSH BC
        LD B,C
bs_2:   LD (DE),A
        INC DE
        DJNZ bs_2
        POP BC
        DJNZ bs_1
        LD C,0
        LD HL,bstext
bs_3:   LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,D
        OR A
        JR Z,bs_4
        CALL puts
        INC HL
        JR bs_3
bs_4:   LD DE,VRAM+267    ; the DOS
        LD HL,t_d240
        LD A,(newdos)
        OR A
        JR NZ,bs_5
        LD HL,t_d232
bs_5:   CALL puts
        LD DE,VRAM+299    ; the card's size, from its boot sector
        PUSH DE
        LD HL,(0xFB0A)
        LD (0xFA26),HL
        LD HL,(0xFB0C)
        LD (0xFA28),HL
        CALL D_READ
        CALL forget
        LD HL,(0xF822)    ; sectors / 65536 = units of 33.5 MB
        LD A,H
        OR A
        JR NZ,bs_gb
        LD A,L
        CP 30
        JR NC,bs_gb
        LD DE,(0xF820)    ; under 1 GB: MB = sectors / 2048
        LD H,L
        LD L,D
        SRL H
        RR L
        SRL H
        RR L
        SRL H
        RR L
        LD A,'M'
        JR bs_sz
bs_gb:  LD DE,15          ; GB = units / 29.8
        ADD HL,DE
        PUSH HL
        LD DE,149
        LD BC,0
bs_6:   OR A              ; first / 149, then the rest
        SBC HL,DE
        JR C,bs_7
        INC BC
        JR bs_6
bs_7:   ADD HL,DE
        LD A,L            ; the remainder / 30
        LD H,B
        LD L,C
        ADD HL,HL
        ADD HL,HL
        ADD HL,BC         ; x 5
        POP BC
bs_8:   SUB 30
        JR C,bs_9
        INC HL
        JR bs_8
bs_9:   LD A,'G'
bs_sz:  POP DE
        PUSH AF
        LD (numv),HL
        LD C,0
        CALL prnum
        LD A,' '
        CALL putc
        POP AF
        CALL putc
        LD A,'B'
        CALL putc
        LD DE,VRAM+331    ; joystick
        LD HL,t_joyy
        LD A,(joyon)
        OR A
        JR NZ,bs_a
        LD HL,t_joyn
bs_a:   CALL puts
        LD DE,VRAM+363
        LD A,(nplug)
        LD L,A
        LD H,0
        LD (numv),HL
        CALL prnum
        LD HL,t_plug
        CALL puts
        LD DE,VRAM+395
        LD HL,(flines)
        LD (numv),HL
        CALL prnum
        LD HL,t_line
        CALL puts
        LD B,90           ; 1.8 seconds, or any key
bs_w:   PUSH BC
        CALL vsync
        CALL scan
        POP BC
        OR A
        JR NZ,bs_k
        DJNZ bs_w
        RET
bs_k:   CP 'B'
        JP Z,k_basic
        CP 'C'
        JP Z,k_cli
        RET
bp_row: CALL bp_c         ; a left end, 8 in the middle, a right end
        LD B,8
bp_r1:  LD A,(HL)
        OR C
        LD (DE),A
        INC DE
        DJNZ bp_r1
        INC HL
        CALL bp_c
        PUSH HL
        LD HL,22
        ADD HL,DE
        EX DE,HL
        POP HL
        RET
bp_c:   LD A,(HL)
        OR C
        LD (DE),A
        INC HL
        INC DE
        RET
t_pan:  DB 14,12,13, 10,0,5, 11,3,7
stripes: DW 0x7021
        DB 0xBF,8
        DW 0x7041
        DB 0xFF,7
        DW 0x7061
        DB 0x9F,6
        DW 0x7081
        DB 0x8F,5
        DW 0x70A1
        DB 0xAF,4
bstext: DW 0x702B
        DB "VZ-DECK 2.0",0
        DW 0x704B
        DB "THE VZ SD SYSTEM",0
        DW 0x708B
        DB "VIBED BY BPM 2027",0
        DW 0x70AB
        DB "VZDOS BY BENNVENN",0
        DW 0x7101
        DB "DOS",0
        DW 0x7121
        DB "SD CARD",0
        DW 0x7141
        DB "JOYSTICK",0
        DW 0x7161
        DB "PLUG-INS",0
        DW 0x7181
        DB "SCREEN",0
        DW 0x71C1
        DB "B:BASIC  C:CLI  ANY KEY:GO",0
        DW 0
t_d240: DB "2.40 OR LATER",0
t_d232: DB "2.32: CANNOT SAVE",0
t_joyy: DB "FOUND",0
t_joyn: DB "NOT FOUND",0
t_plug: DB " FOUND",0
t_line: DB " LINES",0

; ---------------------------------------------------------------- help
k_help: CALL keepcur
        CALL spoff
        CALL tcls
        LD DE,VRAM
        LD HL,helptx
        LD C,0x40
        CALL puts
        LD C,0
        CALL hp_l
        LD C,0x40
        CALL puts
hk_1:   CALL vsync
        CALL scan
        OR A
        JR NZ,hk_1
        LD (lastkey),A
hk_2:   CALL vsync
        CALL scan
        OR A
        JR Z,hk_2
        LD (lastkey),A
        JP rescr
hp_l:   INC HL            ; 14 lines, each ending in 0
        LD B,14
hp_1:   PUSH BC
        PUSH DE
        CALL puts
        INC HL
        POP DE
        PUSH HL
        LD HL,32
        ADD HL,DE
        EX DE,HL
        POP HL
        POP BC
        DJNZ hp_1
        RET
helptx: DB "VZ-DECK 2.0 KEYS                ",0
        DB ". SPACE  UP DOWN",0
        DB "M ,      LEFT RIGHT: TABS",0
        DB "RETURN   OPEN, RUN OR PLAY",0
        DB "A Z      PAGE UP, PAGE DOWN",0
        DB "U        UP TO PARENT FOLDER",0
        DB "F        FIND A FILE BY NAME",0
        DB "V        ADD OR DROP FAVOURITE",0
        DB "S        SORT: NAME, DATE, SIZE",0
        DB "L        ICON TABS OR FULL LIST",0
        DB "T        COLOURS",0
        DB "O        SOUND OUTPUT",0
        DB "B C      BASIC, DOS COMMANDS",0
        DB "E P      VZ-ED, PLAY MUSIC",0
        DB "J R      JOYSTICK, RAM TEST",0
        DB "ANY KEY: BACK                   ",0

; ---------------------------------------------------------------- drawing
rowadr: LD L,A            ; A = text row -> DE = its address
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,(tbase)
        ADD HL,DE
        EX DE,HL
        RET
tcls:   LD A,(inv)        ; the whole screen blank, bar area and all
        OR 0x20
        LD HL,VRAM
        LD DE,VRAM+1
        LD BC,895
        LD (HL),A
        LDIR
        LD HL,VRAM        ; and the ROM prints from the top left
        LD (0x7820),HL
        XOR A
        LD (0x78A6),A
        RET
tplain: LD A,0x20         ; leaving VZ-DECK: green, and the speaker as BASIC expects it
        LD (LATCH),A
        LD (0x783B),A
        JP CLS
putc:   AND 0x3F
        OR C
pc_inv: XOR 0
        LD (DE),A
        INC DE
        RET
puts:   LD A,(HL)
        OR A
        RET Z
        CALL putc
        INC HL
        JR puts
putn:   LD A,(HL)
        CALL putc
        INC HL
        DJNZ putn
        RET
clrrow: PUSH DE
        LD B,32
        LD A,(inv)
        OR 0x20
cw_l:   LD (DE),A
        INC DE
        DJNZ cw_l
        POP DE
        RET
message0: XOR A           ; the info line, blank -> DE
        LD (infod),A
        LD A,(lrows)
        ADD A,2
        CALL rowadr
        JP clrrow
message: PUSH HL          ; HL = text for the info line; it stays until the cursor moves
        CALL message0
        POP HL
        LD C,0
        JP puts
putval: LD C,0            ; HL = table of 16-byte texts, A = which
        JP putval2
prhex:  PUSH AF
        RRCA
        RRCA
        RRCA
        RRCA
        CALL ph1
        POP AF
ph1:    AND 15
        CP 10
        JR C,ph2
        ADD A,7
ph2:    ADD A,'0'
        JP putc
pr2:    PUSH HL           ; A = 0..99 as two digits
        LD H,0xFF
p2_l:   INC H
        SUB 10
        JR NC,p2_l
        ADD A,10
        LD L,A
        LD A,H
        ADD A,'0'
        CALL putc
        LD A,L
        ADD A,'0'
        CALL putc
        POP HL
        RET
prnum:  XOR A             ; numv (16 bit), no blanks in front
        LD (numv+2),A
        PUSH DE
        LD DE,cname
        CALL pr5
        POP DE
        LD HL,cname
        LD B,5
pn_1:   LD A,(HL)
        AND 0x3F
        CP 0x20
        CALL NZ,putc
        INC HL
        DJNZ pn_1
        RET
pr5:    LD HL,pow10       ; numv (24 bit) as 5 digits, leading blanks
        LD B,5
        XOR A
        LD (lz),A
p5_d:   PUSH BC
        LD B,0xFF
p5_c:   INC B
        CALL p5_sub
        JR NC,p5_c
        CALL p5_add
        LD A,B
        POP BC
        OR A
        JR NZ,p5_nz
        LD A,(lz)
        OR A
        JR NZ,p5_z
        LD A,B
        CP 1
        JR Z,p5_z
        LD A,' '
        JR p5_o
p5_z:   XOR A
p5_nz:  PUSH AF
        LD A,1
        LD (lz),A
        POP AF
        ADD A,'0'
p5_o:   CALL putc
        INC HL
        INC HL
        INC HL
        DJNZ p5_d
        RET
p5_sub: PUSH DE
        LD DE,numv
        LD A,(DE)
        SUB (HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(DE)
        SBC A,(HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(DE)
        SBC A,(HL)
        LD (DE),A
        DEC HL
        DEC HL
        POP DE
        RET
p5_add: PUSH DE
        LD DE,numv
        LD A,(DE)
        ADD A,(HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(DE)
        ADC A,(HL)
        LD (DE),A
        INC HL
        INC DE
        LD A,(DE)
        ADC A,(HL)
        LD (DE),A
        DEC HL
        DEC HL
        POP DE
        RET
pow10:  DB 0x10,0x27,0, 0xE8,0x03,0, 100,0,0, 10,0,0, 1,0,0

icon:   PUSH HL           ; HL = record -> A = coloured block for its type
        PUSH DE
        PUSH BC
        LD A,(HL)
        CP 2
        LD C,0x9F         ; folder: yellow
        JR C,ic_x
        LD C,0xBF         ; VZ program: red
        CALL isvz
        JR Z,ic_x
        CALL plugfind     ; something a plug-in plays: magenta
        LD C,0xEF
        JR Z,ic_x
        LD DE,9
        ADD HL,DE
        LD C,0xCF         ; anything else: buff
        LD A,(HL)
        CP 'D'
        JR NZ,ic_x
        INC HL
        LD A,(HL)
        CP 'A'
        JR NZ,ic_x
        LD C,0xDF         ; DAT: cyan
ic_x:   LD A,C
        POP BC
        POP DE
        POP HL
        RET

draw1:  PUSH AF           ; A = index of a row that is on the screen
        LD HL,top
        SUB (HL)
        ADD A,2
        CALL rowadr
        POP AF
drawrow: LD C,0           ; A = index, DE = row start; leaves DE at next row
        LD HL,cur
        CP (HL)
        JR NZ,dr_1
        LD C,0x40
dr_1:   LD B,A
        LD A,(tab)
        CP 3
        LD A,B
        JP Z,drawutl
        JP NC,drawset
        CALL recptr
        CALL icon
        LD (DE),A
        INC DE
        INC HL
        LD A,' '
        CALL putc
        LD B,8
        CALL putn
        LD A,' '
        CALL putc
        LD B,3
        CALL putn         ; HL = rec+12 (attr)
        LD A,' '
        CALL putc
        LD A,(tab)
        OR A
        JP NZ,dr_path
        LD A,(HL)
        AND 0x10
        JR Z,dr_file
        PUSH HL
        LD HL,t_dir
        CALL puts
        POP HL
        JR dr_date
dr_file: PUSH HL
        INC HL
        INC HL
        INC HL
        INC HL
        INC HL            ; rec+17 = size
        PUSH DE
        LD DE,numv
        PUSH BC
        LD BC,3
        LDIR
        POP BC
        POP DE
        LD A,(HL)
        OR A
        JR Z,dr_s1
        LD HL,t_huge
        CALL puts
        JR dr_sd
dr_s1:  LD A,(numv+2)
        CP 2
        JR NC,dr_k
        OR A
        JR Z,dr_b
        LD HL,(numv)
        PUSH DE
        LD DE,0x86A0
        OR A
        SBC HL,DE
        POP DE
        JR NC,dr_k
dr_b:   LD A,' '
        CALL putc
        CALL pr5
        JR dr_sd
dr_k:   LD HL,(numv+1)
        SRL H
        RR L
        SRL H
        RR L
        LD (numv),HL
        XOR A
        LD (numv+2),A
        CALL pr5
        LD A,'K'
        CALL putc
dr_sd:  POP HL
dr_date: LD A,' '
        CALL putc
        PUSH BC
        LD BC,9
        ADD HL,BC
        POP BC
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A            ; HL = FAT date
        OR H
        JP Z,ds_pad
        LD A,L
        AND 0x1F
        CALL pr2
        LD A,'-'
        CALL putc
        LD A,L
        RLCA
        RLCA
        RLCA
        AND 7
        LD B,A
        LD A,H
        AND 1
        RLCA
        RLCA
        RLCA
        OR B
        CALL pr2
        LD A,'-'
        CALL putc
        LD A,H
        SRL A
        ADD A,80
        CP 100
        JR C,dr_y
        SUB 100
dr_y:   CALL pr2
        JP ds_pad
dr_path: PUSH DE          ; favourites and recents: the folder it is in, its end if it is long
        PUSH BC
        LD DE,11
        ADD HL,DE
        LD A,(HL)
        CALL entptr
        LD DE,12
        ADD HL,DE
        LD B,0
        PUSH HL
dq_1:   LD A,(HL)
        OR A
        JR Z,dq_2
        INC HL
        INC B
        JR dq_1
dq_2:   POP HL
        LD A,B
        SUB 17
        JR C,dq_3
        LD E,A
        LD D,0
        ADD HL,DE
dq_3:   POP BC
        POP DE
        CALL puts
        LD A,E
        AND 31
        RET Z
        JP ds_pad

drawlist: LD A,2
        CALL rowadr
        LD A,(lrows)
        LD B,A
        LD A,(top)
dl_l:   PUSH BC
        PUSH AF
        LD HL,count
        CP (HL)
        JR NC,dl_b
        CALL drawrow
        JR dl_n
dl_b:   CALL clrrow
        LD HL,32
        ADD HL,DE
        EX DE,HL
dl_n:   POP AF
        INC A
        POP BC
        DJNZ dl_l
        RET

drawpath: LD A,1
        CALL rowadr
        CALL clrrow
        LD C,0
        LD A,(tab)
        OR A
        JR Z,dp_0
        DEC A
        LD HL,t_heads
        CALL putval2
        JR drawcnt
dp_0:   LD A,(pathlen)
        LD HL,path
        SUB 25
        JR C,dp_1
        LD L,A
        LD H,0
        PUSH DE
        LD DE,path+1
        ADD HL,DE
        POP DE
dp_1:   CALL puts
drawcnt: LD A,1           ; "  3/ 42"
        CALL rowadr
        LD HL,25
        ADD HL,DE
        EX DE,HL
        LD C,0
        LD A,(count)
        OR A
        RET Z
        LD A,(cur)
        INC A
        CALL pr3
        LD A,'/'
        CALL putc
        LD A,(count)
pr3:    LD L,0            ; A = 0..255 as three digits, leading blanks
        LD H,100
        CALL p3_d
        LD H,10
        CALL p3_d
        ADD A,'0'
        JP putc
p3_d:   LD B,0xFF
p3_l:   INC B
        SUB H
        JR NC,p3_l
        ADD A,H
        PUSH AF
        LD A,B
        OR A
        JR NZ,p3_n
        LD A,L
        OR A
        JR NZ,p3_z
        LD A,' '
        JR p3_o
p3_z:   XOR A
p3_n:   LD L,1
        ADD A,'0'
p3_o:   CALL putc
        POP AF
        RET

drawinfo: CALL message0
        LD C,0
        LD A,(tab)
        CP 3
        JR NC,di_set
        LD A,(count)
        OR A
        JR NZ,di_1
        LD A,(tab)
        ADD A,A
        LD L,A
        LD H,0
        PUSH DE
        LD DE,emptys
        ADD HL,DE
        LD E,(HL)
        INC HL
        LD D,(HL)
        EX DE,HL
        POP DE
        JP puts
di_set: LD HL,t_utlh
        JP Z,puts
        LD A,(cur)
        CP 6
        LD HL,t_seth
        JP NZ,puts
        LD HL,t_pict
        CALL puts
        LD HL,(flines)
        LD (numv),HL
        CALL prnum
        LD HL,t_line
        JP puts
di_1:   LD A,(tab)
        OR A
        JR Z,di_2
        LD A,(cur)        ; favourites and recents: as much of the folder as fits
        PUSH DE
        CALL getent
        POP DE
        LD C,0
        LD HL,ebuf+12
        LD B,32
di_p0:  LD A,(HL)
        OR A
        RET Z
        CALL putc
        INC HL
        DJNZ di_p0
        RET
di_2:   LD A,(cur)
        CALL recptr
        LD A,(HL)
        OR A
        JR NZ,di_3
        LD HL,t_parent
        JP puts
di_3:   PUSH HL           ; a shortened name (XXXXXX~1): show the long one
        INC HL
        LD B,8
di_t:   LD A,(HL)
        CP 0x7E
        JR Z,di_lfn
        INC HL
        DJNZ di_t
        POP HL
di_4:   LD A,(HL)
        CP 2
        JR Z,di_f
        LD HL,t_folder
        JP puts
di_lfn: POP HL
        PUSH HL
        PUSH DE
        LD DE,RECSZ-1
        ADD HL,DE
        LD L,(HL)
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,LFN
        ADD HL,DE
        POP DE
        LD A,(HL)
        OR A
        JR Z,di_l2
        POP BC
        LD BC,0x2000
di_l1:  LD A,(HL)
        OR A
        RET Z
        CALL putc
        INC HL
        DJNZ di_l1
        RET
di_l2:  POP HL
        JR di_4
di_f:   CALL isvz
        RET NZ
        PUSH DE
        LD BC,13
        ADD HL,BC
        LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
        LD A,(HL)
        INC HL
        OR (HL)
        OR D
        OR E
        POP DE
        RET Z             ; an empty file
        DEC HL
        DEC HL
        DEC HL
        PUSH DE
        LD DE,0xF800
        LD B,1
        CALL rdsecs
        POP DE
        LD HL,0xF804
        LD BC,0x1000
di_n:   LD A,(HL)
        OR A
        JR Z,di_s
        INC HL
        CP 0x60
        JR C,di_p
        SUB 0x20
        JR di_p
di_s:   LD A,' '
di_p:   CALL putc
        DJNZ di_n
        LD A,' '
        CALL putc
        LD A,(0xF815)
        CP 0xF0
        LD HL,t_basic
        JP Z,puts
        LD HL,t_mc
        CALL puts
        LD A,(0xF817)
        CALL prhex
        LD A,(0xF816)
        JP prhex

t_help: DB "RET:OPEN V:FAVE F:FIND H:HELP   ",0
t_heads: DB "FAVOURITES",0
        DB "RECENTLY PLAYED",0
        DB "UTILITIES",0
        DB "SETUP",0
emptys: DW t_empty,t_nofav,t_norec
t_empty: DB "EMPTY FOLDER",0
t_nofav: DB "PRESS V ON A FILE TO ADD IT HERE",0
t_norec: DB "NOTHING PLAYED YET",0
t_seth: DB "RETURN CHANGES IT",0
t_utlh: DB "RETURN, OR ITS LETTER ANY TIME",0
t_pict: DB "FOR THE ICONS. THIS VZ: ",0
t_dir:  DB " <DIR>",0
t_huge: DB "  HUGE",0
t_folder: DB "FOLDER - RETURN TO OPEN",0
t_parent: DB "BACK TO PARENT FOLDER",0
t_basic: DB "BASIC",0
t_mc:   DB "M/C AT ",0
t_load: DB "LOADING ",0
t_look: DB "LOOKING...",0
t_gone: DB "NOT ON THIS CARD ANY MORE",0
t_noplay: DB "NO PLAYER FOR THIS KIND OF FILE",0
t_deep: DB "TOO MANY FOLDERS DEEP",0
t_full: DB "FAVOURITES ARE FULL (16)",0
t_added: DB "ADDED TO FAVOURITES",0
t_gonef: DB "DROPPED FROM FAVOURITES",0
t_nosave: DB "DONE, BUT NOT SAVED ON THE CARD",0
t_sort: DB "SORTED BY: ",0
t_out:  DB "SOUND OUT: ",0
t_find: DB "FIND:",0
t_findh: DB "SPC:NEXT  RET:OK",0
t_magic: DB "VZDECK20"
t_shnm: DB "SHELL   VZ "
t_cfnm: DB "DECK    CFG"
t_play: DB "PLAY"
t_sys:  DB "SYS     "
