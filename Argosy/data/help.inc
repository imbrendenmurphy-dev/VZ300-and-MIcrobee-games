; the handbook (bank 0: help_show copies a page down)
HELP_ITEMS:
        db 0,2,"N",0,"ROLL LEFT",0,     16,2,"M",0,"ROLL RIGHT",0
        db 0,3,"S",0,"DIVE",0,          16,3,"X",0,"CLIMB",0
        db 0,4,"SPACE",0,"FASTER",0,    16,4,"SHIFT",0,"SLOWER",0
        db 0,5,"A",0,"LASERS",0,        16,5,"F",0,"FIRE SEEKER",0
        db 0,6,"E",0,"ECM JAMMER",0,    16,6,"C",0,"DOCK COMPUTER",0
        db 0,7,"H",0,"HYPERSPACE",0,    16,7,"J",0,"JUMP DRIVE",0
        db 0,8,"CTRL",0,"PAUSE",0,      16,8,":",0,"MUSIC ON/OFF",0
        db 0,10,"1",0,"FRONT VIEW",0,   16,10,"2",0,"REAR VIEW",0
        db 0,11,"3",0,"LEFT VIEW",0,    16,11,"4",0,"RIGHT VIEW",0
        db 0,12,"5",0,"CHASE VIEW",0,   16,12,"V",0,"THIS PAGE",0
        db 0,13,"I",0,"GALAXY CHART",0, 16,13,"O",0,"LOCAL CHART",0
        db 0,14,"P",0,"SYSTEM DATA",0
        db 0FFh
HELP_TIPS:
        db 0,2,"DOCKING",0,0
        db 0,3,0,"LINE UP WITH THE SLOT IN THE",0
        db 0,4,0,"STATION'S FACE AND FLY IN.",0
        db 0,6,"TRADING",0,0
        db 0,7,0,"BUY CHEAP ON FARM WORLDS, SELL",0
        db 0,8,0,"TO INDUSTRY, AND BACK AGAIN.",0
        db 0,9,"CONTRACTS",0,"PRESS C AT A STATION",0
        db 0,10,"PAUSED",0,"Q SOUND OFF   S SOUND ON",0
        db 0,12,"JOYSTICK",0,"FIRE: LASERS",0
        db 9,13,0,"ARM: SEEKER",0
        db 9,14,0,"J ON THE TITLE: ON/OFF",0
        db 0FFh
HELP_END:
        ASSERT HELP_END-HELP_TIPS <= 512 && HELP_TIPS-HELP_ITEMS <= 512
