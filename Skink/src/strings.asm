; =====================================================================
;  strings.asm - text (ASCII; 1-3 are the status icons, 10h-13h change
;  the ink: 10h green, 11h yellow, 12h blue, 13h red)
; =====================================================================

txt_piece:      db "A MOSAIC PIECE!",0
txt_crown:      db "A LOST CROWN!",0
txt_key:        db "THE SAFES SPRING OPEN",0
txt_blocked:    db "THE WAY IS BLOCKED",0
txt_opened:     db "OPENED: ",0
txt_sealed:     db "THE SUN GATE IS SEALED",0
txt_askquit:    db "GIVE UP THIS GAME? Y/N",0
txt_askreset:   db "RESTART THIS CAVERN? Y/N",0
txt_paused:     db "PAUSED - PRESS A KEY",0
txt_unknown:    db "? ? ?",0

; ---------------------------------------------------------------- title
title_lines:
        db 25,YELLOW,"AND THE SUN MOSAIC",0
        db 53,RED,"ViBED by BPM FOR THE VZ300",0
        db 0FFh
txt_start:      db "PRESS SPACE TO PLAY",0
txt_ttrial:     db "PRESS T: TIME TRIAL",0      ; (as long)
txt_trial_h:    db " TIME TRIALS         PAR    BEST",0
txt_trial_k:    db " UP DOWN  SPACE:START BREAK:BACK",0
txt_notime:     db "-:--.-",0
txt_cleared:    db "CLEARED IN ",0
txt_newbest:    db "A NEW BEST! ",0
txt_beatpar:    db "PAR BEATEN! ",0
txt_best:       db "BEST ",0


; ---------------------------------------------------------------- story
txt_story_h:    db "THE TALE",0
story_lines:
        db 9,YELLOW,"LONG AGO THE SUN MOSAIC LIT THE",0
        db 15,YELLOW,"DEEPS BELOW THE SUNLIT HOLLOW.",0
        db 21,YELLOW,"IT SHATTERED INTO 24 PIECES,",0
        db 27,YELLOW,"AND THE GLOOM CREPT IN.",0
        db 35,GREEN,"FIND EVERY GEM AND EVERY PIECE,",0
        db 41,GREEN,"CRUSH EVERY BEAST - EVEN EGGS -",0
        db 47,GREEN,"AND THE SUN GATE WILL OPEN.",0
        db 59,RED,"THE DEEP REMEMBERS ALL YOU DO.",0
        db 0FFh

; ---------------------------------------------------------------- guide
txt_guide_h:    db "WHO IS WHO IN THE DEEP",0
guide_tab:
        db E_PLAYER : dw g_n0, g_d0
        db E_GEM : dw g_n1, g_d1
        db E_PIECE : dw g_n2, g_d2
        db E_CROWN : dw g_n3, g_d3
        db E_ROCK : dw g_n4, g_d4
        db E_EGG : dw g_n5, g_d5
        db E_MONSTER : dw g_n6, g_d6
        db E_SPIRIT0 : dw g_n7, g_d7
        db E_CAGE : dw g_n8, g_d8
        db E_SKULL : dw g_n9, g_d9
        db E_FUNGUS : dw g_n10, g_d10
        db E_KEY : dw g_n11, g_d11
        db E_SAFE : dw g_n12, g_d12
        db E_SWITCH : dw g_n13, g_d13
        db E_TRANS : dw g_n14, g_d14
        db E_GATE : dw g_n15, g_d15
g_n0:   db "SKINK",0
g_d0:   db "THAT IS YOU",0
g_n1:   db "GEM",0
g_d1:   db "TAKE THEM ALL",0
g_n2:   db "MOSAIC PIECE",0
g_d2:   db "24 TO FIND",0
g_n3:   db "CROWN",0
g_d3:   db "HIDDEN TREASURE",0
g_n4:   db "ROCK",0
g_d4:   db "FALLS AND ROLLS",0
g_n5:   db "EGG",0
g_d5:   db "DROP TO HATCH",0
g_n6:   db "GLOOM BEAST",0
g_d6:   db "CRUSH WITH ROCK",0
g_n7:   db "SPIRIT",0
g_d7:   db "HUGS LEFT WALLS",0
g_n8:   db "CAGE",0
g_d8:   db "TRAPS A SPIRIT",0
g_n9:   db "SKULLS",0
g_d9:   db "DEADLY",0
g_n10:  db "MOULD",0
g_d10:  db "GROWS IN SPACE",0
g_n11:  db "KEY",0
g_d11:  db "OPENS THE SAFES",0
g_n12:  db "SAFE",0
g_d12:  db "FULL OF GEMS",0
g_n13:  db "SWITCH",0
g_d13:  db "OPENS GATES",0
g_n14:  db "TRANSPORTER",0
g_d14:  db "TO FAR CAVERNS",0
g_n15:  db "SUN GATE",0
g_d15:  db "THE WAY HOME",0
txt_keys_h:     db "HOW TO PLAY",0
keys_lines:
        db 10,YELLOW,"Q A O P OR THE CURSOR KEYS",0
        db 16,YELLOW,"(OR A JOYSTICK) MOVE AND DIG",0
        db 25,GREEN,11h,"SPACE  ",10h,"WORLD STATUS AND HINTS",0
        db 31,GREEN,11h,"R      ",10h,"RESTART THIS CAVERN   ",0
        db 37,GREEN,11h,"RETURN ",10h,"PAUSE                 ",0
        db 43,GREEN,11h,"BREAK  ",10h,"GIVE UP               ",0
        db 52,RED,"DYING ONLY RESETS THIS CAVERN.",0
        db 58,RED,"R CAN UNDO ANY MISTAKE.",0
        db 0FFh

; ---------------------------------------------------------------- records
txt_rec_h:      db "THE GREATEST EXPLORERS",0
txt_rec_cols:   db 10h,"   NAME DONE    TIME  DEATHS",0
txt_name_h:     db "A NEW RECORD!",0
txt_name_q:     db "YOUR NAME, EXPLORER?",0
txt_name_help:  db "UP/DOWN LETTER, SPACE: DONE",0

; ---------------------------------------------------------------- status
txt_status_h:   db "THE WORLD BELOW",0
txt_status_keys: db "SPACE: CAVERNS  OTHER KEY: PLAY",0
txt_alldone:    db "ALL GATHERED - TO THE SUN GATE!",0
txt_gems:       db "GEMS  ",0
txt_pieces:     db "PIECES ",0
txt_mons:       db "BEASTS ",0
txt_crowns:     db "CROWNS ",0
txt_time:       db "TIME ",0
txt_deaths:     db "DEATHS ",0
txt_table_h:    db " CAVERNS BELOW       GEM  PC  BS",0
txt_table_k:    db " ANY KEY TO PLAY ON             ",0

; ---------------------------------------------------------------- ending
txt_end_h:      db "THE SUN RISES AGAIN",0
end_lines:
        db 34,YELLOW,"THE SUN MOSAIC IS WHOLE AGAIN",0
        db 40,YELLOW,"AND LIGHT FILLS THE CAVERNS.",0
        db 46,GREEN,"WELL DONE, SKINK!",0
        db 0FFh
