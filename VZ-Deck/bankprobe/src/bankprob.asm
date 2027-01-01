; BANKPROB: does any unused bit of ports 55 (0x37) and 58 (0x3A) bring out more of the SD loader's 128K?
; All of this, its data and its stack are in the VZ300's own RAM below B800, which no switch can move.
; Interrupts stay off. The SD card's ports are never touched.
;   port 55: bit 0 = RAM, not the loader's ROM, at 4000 (always 1 here); bit 1 = which DOS RAM bank;
;            bit 2 = which upper RAM bank; bit 3 = the light
;   port 58: bit 0 = VZ300 mode (always 1 here, or the loader's RAM would clash with the VZ's own)
; 1. 16 marks go into each of the four known banks (what was there is kept, and put back at the end).
; 2. Every other setting of both ports is tried and the marks looked for. Nothing is written meanwhile.
; 3. Only if something unknown turned up, and T is pressed: is it RAM, and is it RAM we already had?
V       EQU 0x8E00
save    EQU V             ; 64
cnt     EQU V+64          ; 2: settings that showed unknown memory
odd     EQU V+66          ; 2: known banks, but not the ones bits 1 and 2 of port 55 ask for
nlst    EQU V+68
list    EQU V+69          ; 4 x (port 55, port 58, window)
mode    EQU V+81
p55     EQU V+82
p58     EQU V+83
idd     EQU V+84
idu     EQU V+85
sum0    EQU V+86          ; 2
wadr    EQU V+88          ; 2
org0    EQU V+90
ramok   EQU V+91
stored  EQU V+92
        ORG 0x8000
start:  DI
        LD SP,0x8FF0
        IM 1
        XOR A
        LD (0x6800),A
        LD (stored),A
        CALL base
        LD HL,0x9000      ; a VZ200 has nothing of its own up here
        LD A,(HL)
        LD B,A
        LD (HL),0x55
        LD A,5
        OUT (0x37),A
        LD A,(HL)
        LD C,A
        LD (HL),0xAA
        CALL base
        LD A,(HL)
        LD D,A
        LD A,5
        OUT (0x37),A
        LD (HL),C
        CALL base
        LD (HL),B
        LD A,D
        CP 0xAA           ; the VZ300's own RAM: the same byte either way
        JR Z,again
        CALL cls
        LD DE,0x7000
        LD HL,t_200
        CALL puts
        JP keys
again:  CALL cls
        LD SP,0x8FF0
        LD HL,cnt
        LD DE,cnt+1
        LD BC,28
        LD (HL),0
        LDIR
        LD HL,screen      ; row, text
ag_1:   LD A,(HL)
        INC HL
        CP 0xFF
        JR Z,ag_2
        CALL row
        CALL puts
        INC HL
        JR ag_1
ag_2:   XOR A
        CALL walk         ; keep
        LD A,1
        LD (stored),A
        CALL walk         ; mark
; ---- one bit at a time
        LD B,1
on_1:   PUSH BC
        LD A,B
        ADD A,3
        CALL row
        LD A,B
        ADD A,'0'
        CALL putc
        LD A,1            ; 1 << B
on_2:   ADD A,A
        DJNZ on_2
        OR 1
        LD (p55),A
        LD C,A
        LD A,1
        LD (p58),A
        INC DE
        INC DE
        INC DE
        INC DE
        PUSH BC
        CALL tryit
        CALL show
        POP BC
        LD A,C
        LD (p58),A
        LD A,1
        LD (p55),A
        LD A,E
        ADD A,7
        LD E,A
        CALL tryit
        CALL show
        POP BC
        INC B
        LD A,B
        CP 8
        JR NZ,on_1
; ---- all 128 x 128 of them
        LD A,1
        LD (p55),A
al_1:   LD A,11
        CALL row
        LD HL,t_try
        CALL puts
        LD A,(p55)
        CALL prhex
        LD A,1
        LD (p58),A
al_2:   CALL tryit
        LD HL,idd
        LD A,(HL)
        INC HL
        CP '?'
        JR Z,al_unk
        LD A,(HL)
        CP '?'
        JR Z,al_unk
        LD A,(p55)        ; the banks that were asked for?
        RRCA
        LD C,A
        AND 1
        ADD A,'0'
        LD B,A
        LD A,(idd)
        CP B
        JR NZ,al_odd
        LD A,C
        RRCA
        AND 1
        ADD A,'0'
        LD B,A
        LD A,(idu)
        CP B
        JR Z,al_n
al_odd: LD HL,(odd)
        INC HL
        LD (odd),HL
        JR al_n
al_unk: LD HL,(cnt)
        INC HL
        LD (cnt),HL
        LD A,(nlst)       ; not seen with one bit alone: keep the first
        OR A
        CALL Z,keep
al_n:   LD A,(p58)
        ADD A,2
        LD (p58),A
        JR NC,al_2
        LD A,(p55)
        ADD A,2
        LD (p55),A
        JR NC,al_1
; ---- the answer
        LD A,11
        CALL row
        LD HL,t_all
        CALL puts
        LD A,12
        CALL row
        LD HL,t_unk
        CALL puts
        LD HL,(cnt)
        CALL pr5
        LD A,13
        CALL row
        LD HL,t_odd
        CALL puts
        LD HL,(odd)
        CALL pr5
        LD A,14
        CALL row
        LD HL,(cnt)
        LD A,H
        OR L
        LD HL,t_no
        JR Z,an_1
        LD HL,t_yes
an_1:   CALL puts
keys:   LD BC,0           ; let go first
ky_0:   LD A,(0x6800)
        OR 0xC0
        INC A
        JR NZ,keys
        DJNZ ky_0
ky_1:   LD A,(0x68FB)
        BIT 1,A
        JR Z,quit
        LD A,(stored)     ; nothing but X on a VZ200
        OR A
        JR Z,ky_1
        LD A,(0x68FE)
        BIT 5,A
        JR Z,redo
        BIT 0,A
        JR NZ,ky_1
        LD A,(nlst)
        OR A
        JR Z,ky_1
        JP stage2
redo:   LD A,2
        CALL walk
        JP again
quit:   LD A,(stored)
        OR A
        LD A,2
        CALL NZ,walk
        CALL base
        XOR A             ; the loader's ROM back at 4000, and start again from the top
        OUT (0x37),A
        JP 0

; ---------------------------------------------------------------- is the unknown memory RAM, and is it new?
stage2: LD A,10
st_c:   PUSH AF           ; rows 10-14 blank
        CALL row
        LD HL,t_blk
        CALL puts
        POP AF
        INC A
        CP 15
        JR NZ,st_c
        LD HL,list
        LD B,0
st_1:   LD A,(nlst)
        CP B
        JP Z,st_x
        PUSH BC
        LD A,(HL)
        LD (p55),A
        INC HL
        LD A,(HL)
        LD (p58),A
        INC HL
        LD A,(HL)
        INC HL
        PUSH HL
        LD H,A            ; the page of the window
        LD L,0x40
        LD (wadr),HL
        LD A,B
        ADD A,10
        CALL row
        LD HL,t_55
        CALL puts
        LD A,(p55)
        CALL prhex
        LD HL,t_58
        CALL puts
        LD A,(p58)
        CALL prhex
        LD A,' '
        CALL putc
        LD A,(wadr+1)
        CALL prhex
        XOR A
        CALL prhex
        LD A,' '
        CALL putc
        PUSH DE
        CALL sumall
        LD (sum0),HL
        LD HL,(wadr)
        CALL set
        LD A,(HL)
        LD (org0),A
        LD B,0
        LD (HL),0x5A
        LD A,(0)          ; something else on the bus
        LD A,(HL)
        CP 0x5A
        JR NZ,st_2
        LD (HL),0xA5
        LD A,(0)
        LD A,(HL)
        CP 0xA5
        JR NZ,st_2
        INC B
st_2:   LD A,(org0)
        CPL
        LD (HL),A
        LD A,B
        LD (ramok),A
        CALL base
        CALL sumall       ; did that change anything we can already reach?
        LD DE,(sum0)
        OR A
        SBC HL,DE
        PUSH AF
        CALL set
        LD HL,(wadr)
        LD A,(org0)
        LD (HL),A
        CALL base
        POP AF
        POP DE
        LD HL,t_mov
        JR NZ,st_3
        LD A,(ramok)
        OR A
        LD HL,t_new
        JR NZ,st_3
        LD HL,t_rom
st_3:   CALL puts
        POP HL
        POP BC
        INC B
        JP st_1
st_x:   LD A,14
        CALL row
        LD HL,t_pho
        CALL puts
        XOR A
        LD (nlst),A
        JP keys
sumall: LD HL,0           ; the 56K in reach, added up
        LD A,1
        CALL su_d
        LD A,3
        CALL su_d
        LD A,1
        CALL su_u
        LD A,5
        CALL su_u
        JP base
su_d:   LD BC,0x4028      ; page, pages
        JR su_1
su_u:   LD BC,0xB848
su_1:   OUT (0x37),A
        LD D,B
        LD E,0
su_2:   LD A,(DE)
        ADD A,L
        LD L,A
        JR NC,su_3
        INC H
su_3:   INC E
        JR NZ,su_2
        INC D
        DEC C
        JR NZ,su_2
        RET

; ---------------------------------------------------------------- the ports
base:   LD A,1
        OUT (0x3A),A
        OUT (0x37),A
        RET
set:    LD A,(p58)
        OUT (0x3A),A
        LD A,(p55)
        OUT (0x37),A
        RET
tryit:  PUSH DE           ; which banks does this setting show? -> idd, idu: '0', '1' or '?'
        CALL set
        LD HL,w_dos
        LD B,0
        CALL ident
        LD (idd),A
        LD HL,w_up
        LD B,0x20
        CALL ident
        LD (idu),A
        CALL base
        POP DE
        RET
ident:  LD E,(HL)
        INC HL
        LD D,(HL)
        DEC HL
        LD A,(DE)
        XOR 0xA5
        LD C,A
        AND 0xEF
        CP B
        LD A,'?'
        RET NZ
        LD B,4            ; all 16 marks, at four places in the window
id_1:   LD E,(HL)
        INC HL
        LD D,(HL)
        INC HL
id_2:   LD A,(DE)
        XOR 0xA5
        CP C
        LD A,'?'
        RET NZ
        INC C
        INC DE
        LD A,C
        AND 3
        JR NZ,id_2
        DJNZ id_1
        LD A,C
        DEC A
        RRCA
        RRCA
        RRCA
        RRCA
        AND 1
        ADD A,'0'
        RET
walk:   LD (mode),A       ; 0 keep what is there, 1 put the marks in, 2 put it back
        LD HL,w_all
        LD DE,save
        LD C,0xA5
        LD B,4
wk_1:   LD A,(HL)
        INC HL
        OUT (0x37),A
        PUSH HL
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A
        PUSH BC
        LD B,4
wk_2:   PUSH BC
        PUSH HL
        LD A,(HL)
        INC HL
        LD H,(HL)
        LD L,A
        LD B,4
wk_3:   LD A,(mode)
        OR A
        JR NZ,wk_4
        LD A,(HL)
        LD (DE),A
        JR wk_6
wk_4:   DEC A
        LD A,(DE)
        JR NZ,wk_5
        LD A,E            ; the mark: A5 xor its number
        AND 63
        XOR 0xA5
wk_5:   LD (HL),A
wk_6:   INC HL
        INC E
        DJNZ wk_3
        POP HL
        INC HL
        INC HL
        POP BC
        DJNZ wk_2
        POP BC
        POP HL
        INC HL
        INC HL
        DJNZ wk_1
        JP base
w_all:  DB 1
        DW w_dos
        DB 3
        DW w_dos
        DB 1
        DW w_up
        DB 5
        DW w_up
w_dos:  DW 0x4010,0x5410,0x6010,0x67F0
w_up:   DW 0xB810,0xC810,0xE010,0xFFF0

keep:   LD HL,nlst        ; one for stage 2
        LD A,(HL)
        CP 4
        RET NC
        INC (HL)
        LD C,A
        ADD A,A
        ADD A,C
        LD C,A
        LD B,0
        LD HL,list
        ADD HL,BC
        LD A,(p55)
        LD (HL),A
        INC HL
        LD A,(p58)
        LD (HL),A
        INC HL
        LD A,(idd)
        CP '?'
        LD A,0x40
        JR Z,kp_1
        LD A,0xC0
kp_1:   LD (HL),A
        RET
show:   LD HL,idd         ; "D0 U0" at DE
        LD A,'D'
        CALL sh_1
        INC DE
        LD HL,idu
        LD A,'U'
        CALL sh_1
        LD A,(idd)
        CP '?'
        JP Z,sh_k
        LD A,(idu)
        CP '?'
        RET NZ
sh_k:   PUSH DE
        CALL keep
        POP DE
        RET
sh_1:   CALL putc
        LD A,(HL)
        CP '?'
        JP NZ,putc
        LD A,0x3F         ; the other way round: look here
        LD (DE),A
        INC DE
        RET

; ---------------------------------------------------------------- text
cls:    LD HL,0x7000
        LD DE,0x7001
        LD BC,511
        LD (HL),0x60
        LDIR
        RET
row:    PUSH HL           ; A = row -> DE
        LD L,A
        LD H,0
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        ADD HL,HL
        LD DE,0x7000
        ADD HL,DE
        EX DE,HL
        POP HL
        RET
putc:   AND 0x3F
        OR 0x40
        LD (DE),A
        INC DE
        RET
puts:   LD A,(HL)
        OR A
        RET Z
        CALL putc
        INC HL
        JR puts
prhex:  PUSH AF
        RRCA
        RRCA
        RRCA
        RRCA
        CALL ph_1
        POP AF
ph_1:   AND 15
        CP 10
        JR C,ph_2
        ADD A,7
ph_2:   ADD A,'0'
        JR putc
pr5:    LD BC,0-10000     ; HL as 5 digits
        CALL p5_1
        LD BC,0-1000
        CALL p5_1
        LD BC,0-100
        CALL p5_1
        LD BC,0-10
        CALL p5_1
        LD A,L
        ADD A,'0'
        JR putc
p5_1:   LD A,'0'-1
p5_2:   INC A
        ADD HL,BC
        JR C,p5_2
        OR A
        SBC HL,BC
        JR putc
screen: DB 0,"BANK PROBE 1.0     BPM 2026-27",0
        DB 1,"HIDDEN RAM IN THE SD LOADER?",0
        DB 3,"BIT  PORT 55    PORT 58",0
        DB 15,"R:AGAIN  X:EXIT",0
        DB 0xFF
t_try:  DB "TRYING PORT 55 = ",0
t_all:  DB "ALL 16384 SETTINGS TRIED",0
t_unk:  DB "SHOWED UNKNOWN MEMORY:  ",0
t_odd:  DB "SHOWED THE OTHER BANKS: ",0
t_no:   DB "NO HIDDEN RAM FOUND",0
t_yes:  DB "SOMETHING NEW! T:WRITE TEST",0
t_55:   DB "55=",0
t_58:   DB " 58=",0
t_new:  DB "NEW RAM",0
t_mov:  DB "KNOWN, MOVED",0
t_rom:  DB "NOT RAM",0
t_pho:  DB "PLEASE TAKE A PHOTO OF THIS",0
t_blk:  DB "                                ",0
t_200:  DB "THIS TEST IS FOR A VZ300.  X:EXIT",0
