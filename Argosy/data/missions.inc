; missions.asm's words (bank 0): numbered, by nth_str
MISSION_TEXT:
        db "CONTRACT LOST: TOO LATE",0
        db "YOUR DELIVERY IS FOR HERE: DOCK",0
        db "MARK AHEAD: ",0
        db "ONE DOWN: THE TRAIL LEADS ON",0
        db "CONTRACT DONE: YOU ARE PAID",0
        db " JUMPS",0
        db " UNITS",0
        db " OF 3",0
        db "NOT ENOUGH ROOM IN YOUR HOLD",0
        db "CONTRACTS DONE ",0
        db "COURIER",0
        db "FREIGHT",0
        db "HUNT",0
        db "THE FLEET",0
        db "TAKE A SEALED PACKAGE THERE AND",0
        db "DOCK. IT NEEDS NO ROOM.",0
        db "CARRY GOODS THERE IN YOUR HOLD",0
        db "AND DOCK. THEY ARE NOT YOURS.",0
        db "A WARLORD PREYS ON SHIPS THERE.",0
        db "DESTROY IT AND YOU ARE PAID.",0
        db "FIND THE BLACK FLEET'S CAPTAINS,",0
        db "ONE BY ONE, AND FINISH THEM.",0
        db "CONTRACT DONE",0
        db "THE GOODS ARE SAFELY HERE.",0
        db "YOU EARN       CREDITS",0
        db " ",0
        db "THE BLACK FLEET IS NO MORE",0
        db "ITS LAST CAPTAIN IS DUST, AND",0
        db "THE SPACELANES ARE FREE AGAIN.",0
        db "EVERY STATION KNOWS YOUR NAME.",0
MT_LATE         equ 0
MT_HERE         equ 1
MT_MARK         equ 2
MT_TRAIL        equ 3
MT_PAID         equ 4
MT_JUMPS        equ 5
MT_UNITS        equ 6
MT_STAGE        equ 7
MT_FULL         equ 8
MT_JOBS         equ 9
MT_KINDS        equ 10
MT_ABOUT        equ 14
MT_DONE         equ 22
MT_STORY        equ 26
MARKS:  db "BLACK MEG",0,"IRON TOM",0,"THE WIDOW",0,"RED HARALD",0
        db "OLD SCRATCH",0,"LADY KNIFE",0,"DEAD SIMON",0,"THE ABBOT",0
