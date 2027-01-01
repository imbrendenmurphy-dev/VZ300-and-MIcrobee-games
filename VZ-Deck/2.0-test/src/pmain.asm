; PLAYMID.VZ / PLAYMOD.VZ: VZ-DECK 1.0's built-in MIDI and MOD player as a plug-in.  VIBED BY BPM 2026-27
; Runs at 0x8000 (a stub moves it there from 0xA000). HO = the hand-over block VZ-DECK fills in.
VRAM    EQU 0x7000
HO      EQU 0x7FC0
CLS     EQU 0x01C9
PRINT   EQU 0x28A7
D_NEXT  EQU 0x48BF
D_NCLUS EQU 0x49F8
D_RDSEC EQU 0x575D
D_C2S   EQU 0x480D
D_READ  EQU 0x578E

start:  DI
        LD SP,0xFFFF
        LD HL,BSS0
        LD DE,BSS0+1
        LD BC,BSSN-1
        LD (HL),0
        LDIR
        LD HL,blk_src
        LD DE,0x6000
        LD BC,blk_end0-0x6000
        LDIR
        LD A,(HO+2)
        LD (joyon),A
        LD HL,HO+11       ; a directory record as the player expects it
        LD DE,prec+1
        LD BC,11
        LDIR
        LD HL,HO+3
        LD DE,prec+13
        LD BC,8
        LDIR
        LD A,(HO+29)
        LD (outmode),A
        CALL outset
        CALL scan
        LD (lastkey),A
        LD HL,prec
        LD A,(prec+10)
        CP 'O'
        JP Z,play_mod
        JP play_mid
prec:   DS 24

savepos: RET
reenter: DI
        LD SP,0xFFFF
        XOR A
        LD (SPK),A
        LD HL,rl_src
        LD DE,0x7600
        LD BC,rl_end-rl_src
        LDIR
        JP 0x7600
rl_src: LD HL,0x4456       ; "VD": tells the shell it is coming back
        LD (HO),HL
        LD HL,HO+22
        LD DE,0xFA12
        LD BC,4
        LDIR
        LD HL,0x7FE8
        LD (0xFB80),HL
        LD HL,(HO+26)
        LD DE,511
        ADD HL,DE
        LD A,H
        SRL A
        LD (HO+28),A
        CALL D_C2S
        CALL D_READ
        DI
rl_l:   LD HL,HO+28
        DEC (HL)
        JR Z,rl_x
        LD HL,(0xFB80)
        LD DE,512
        ADD HL,DE
        LD (0xFB80),HL
        CALL D_NEXT
        DI
        JR rl_l
rl_x:   LD HL,0xF800
        LD (0xFB80),HL
        JP 0x8000
rl_end:
